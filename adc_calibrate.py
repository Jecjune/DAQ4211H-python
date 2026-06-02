#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
DAQ4211H ADC 通道零点自动校准脚本
===================================
功能:
  1. 读取 adc_config.yaml 配置 (采样频率、通道数、量程、带宽等)
  2. 以 gain=1.0, offset=0.0 启动 ADC 连续采集 10 秒
  3. 计算各通道所有采样点的电压均值
  4. 将 offset = -mean 写回 YAML 配置文件

校准公式: 实际电压 = 原始电压 × gain + offset
  - 当输入为 0V 时，原始电压读数为 mean_V，则 offset = -mean_V
  - 这样校准后 0V 输入 → 0V 输出

使用步骤:
  1. 将需要校准的通道输入端短接至 GND (确保输入为 0V)
  2. 运行本脚本: python adc_calibrate.py
  3. 校准完成后 offset 自动写入 adc_config.yaml
  4. 运行 example_daq4211h_yaml.py 将自动应用校准参数
"""

import os
import sys
import time

import yaml

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from libdaq2.libdaq2 import *

# ──────────────────────────────────────────────────
# 配置常量
# ──────────────────────────────────────────────────
CONFIG_FILENAME = "adc_config.yaml"
CALIBRATION_DURATION = 10  # 校准采集时长 (秒)

# 电压量程字符串 → 整型常量 的映射 (与 example_daq4211h_yaml.py 一致)
VOLTAGE_RANGE_MAP = {
    "75V": 0,   # RANGE_N75V_P75V
    "60V": 1,   # RANGE_N60V_P60V
    "30V": 2,   # RANGE_N30V_P30V
    "15V": 3,   # RANGE_N15V_P15V
}

# 带宽字符串 → 整型常量 的映射 (与 example_daq4211h_yaml.py 一致)
BANDWIDTH_MAP = {
    "low":  0,  # BandWidth_Low  ~25kHz
    "high": 1,  # BandWidth_High ~220kHz
}


# ──────────────────────────────────────────────────
# 配置文件读写
# ──────────────────────────────────────────────────
def get_config_path():
    """返回配置文件路径 (脚本所在目录下的 adc_config.yaml)"""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(script_dir, CONFIG_FILENAME)


def load_config():
    """加载 YAML 配置文件"""
    config_path = get_config_path()
    if not os.path.exists(config_path):
        print(f"[ERROR] 配置文件不存在: {config_path}")
        print("请先运行 example_daq4211h_yaml.py 生成默认配置文件")
        sys.exit(1)

    with open(config_path, "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)

    if config is None or "adc" not in config:
        print("[ERROR] 配置文件格式无效，缺少 'adc' 段")
        sys.exit(1)

    adc_cfg = config["adc"]
    ch_settings = adc_cfg.get("channel_settings", [])

    # 补全缺失的 gain / offset 字段
    for ch_cfg in ch_settings:
        if "gain" not in ch_cfg:
            ch_cfg["gain"] = 1.0
        if "offset" not in ch_cfg:
            ch_cfg["offset"] = 0.0

    eth_cfg = config.get("eth_device", None)
    return adc_cfg, eth_cfg, config, config_path


def write_offsets(config_path, config, offsets):
    """将校准后的 offset 值写回 YAML 文件"""
    ch_settings = config["adc"]["channel_settings"]
    for i, offset in enumerate(offsets):
        if i < len(ch_settings):
            ch_settings[i]["offset"] = round(offset, 9)

    with open(config_path, "w", encoding="utf-8") as f:
        yaml.dump(config, f, allow_unicode=True, default_flow_style=False, sort_keys=False)


# ──────────────────────────────────────────────────
# ADC 配置与校准采集
# ──────────────────────────────────────────────────
def configure_adc(device_daq4211, cfg, ch_num):
    """配置 ADC，校准期间使用 gain=1.0, offset=0.0 获得原始读值"""
    ch_settings = cfg["channel_settings"]

    # 通道量程
    ch_range = [VOLTAGE_RANGE_MAP[ch_settings[i]["voltage_range"]] for i in range(8)]
    device_daq4211.ADC.set_propertyIntArrary(b"InputRange", ch_range)

    # 通道带宽
    ch_bandwidth = [BANDWIDTH_MAP[ch_settings[i]["bandwidth"]] for i in range(8)]
    device_daq4211.ADC.set_propertyIntArrary(b"BandWidth", ch_bandwidth)

    # 校准期间使用默认 gain/offset，以获得未经用户校准的原始值
    for i in range(ch_num):
        device_daq4211.ADC.set_channelGainOffset(i, 1.0, 0.0)

    # 采样模式
    sample_mode = cfg.get("sample_mode", "continuous")
    mode_map = {"oneshot": b"OneShot", "continuous": b"Continuous"}
    device_daq4211.ADC.set_propertyString(b"SampleMode", mode_map[sample_mode])

    # 通道数
    device_daq4211.ADC.set_propertyInt(b"Channels", ch_num)

    # 采样频率 (连续模式)
    if sample_mode == "continuous":
        device_daq4211.ADC.set_propertyInt(b"Frequency", cfg["frequency"])
        device_daq4211.ADC.set_propertyInt(b"Cycles", 0)

    # 同步配置
    device_daq4211.ADC.sync_channelsetting()
    print("  ADC 配置同步完成 (gain=1.0, offset=0.0)")


def calibration_collect(device_daq4211, cfg, ch_num):
    """执行 10 秒校准采集，返回各通道均值和总采样点数"""
    samples_per = cfg["samples_per_read"]
    read_len = ch_num * samples_per

    # 各通道累计和
    sum_per_channel = [0.0] * ch_num
    total_samples = 0  # 每通道的采样点数

    # 启动采样
    device_daq4211.ADC.clear_buffer()
    device_daq4211.ADC.send_command(b"StartTask")
    device_daq4211.ADC.send_command(b"SoftTrigger")

    print(f"\n开始校准采集 ({CALIBRATION_DURATION} 秒)...")
    start_time = time.time()

    try:
        while time.time() - start_time < CALIBRATION_DURATION:
            result = device_daq4211.ADC.read_analog_sync(read_len, 100)
            actual_len = len(result)

            if actual_len > 0:
                for ch in range(ch_num):
                    ch_data = device_daq4211.ADC.extractChannelData(result, ch_num, ch)
                    if len(ch_data) > 0:
                        sum_per_channel[ch] += sum(ch_data)
                total_samples += actual_len // ch_num

            elapsed = time.time() - start_time
            print(f"\r  已采集: {elapsed:.1f}s / {CALIBRATION_DURATION}s  "
                  f"| 累计点数: {total_samples}/ch", end="")
            sys.stdout.flush()

    finally:
        print()
        device_daq4211.ADC.send_command(b"Stop")
        device_daq4211.ADC.send_command(b"StopTask")

    if total_samples == 0:
        print("[ERROR] 校准采集期间未收到任何数据")
        return None

    means = [s / total_samples for s in sum_per_channel]
    return means, total_samples


# ──────────────────────────────────────────────────
# 主入口
# ──────────────────────────────────────────────────
if __name__ == "__main__":
    print("=" * 60)
    print("DAQ-4211H ADC 通道零点自动校准")
    print("=" * 60)
    print("\n提示: 请确保需要校准的通道输入端已短接至 GND (0V)")
    print()

    # ---------- 1. 加载配置 ----------
    try:
        adc_cfg, eth_cfg, raw_config, config_path = load_config()
    except Exception as e:
        print(f"\n[ERROR] 配置加载失败: {e}")
        sys.exit(1)

    ch_num = adc_cfg["channels"]
    print(f"配置文件: {config_path}")
    print(f"通道数:   {ch_num}")
    print(f"采样频率: {adc_cfg['frequency']} Hz")
    print(f"校准时长: {CALIBRATION_DURATION} 秒")
    print()
    print("校准前通道参数:")
    for i in range(ch_num):
        ch = adc_cfg["channel_settings"][i]
        print(f"  CH{i}: {ch['voltage_range']}, gain={ch['gain']}, offset={ch['offset']}")

    # ---------- 2. 初始化 libdaq 和设备 ----------
    libdaq2_init_dev(DEV_TYPE_ETH | DEV_TYPE_USB)
    version = libdaq2_get_version()
    print(f"\nlibdaq 库版本: {version.major_ver}.{version.minor_ver}.{version.micro_ver}")

    if eth_cfg and eth_cfg.get("enabled"):
        try:
            libdaq2_device_add_eth(eth_cfg["sn"], eth_cfg["ip"])
            print(f"以太网设备已注册: {eth_cfg['sn']}")
        except Exception as e:
            if "DUPLICATE_DEVICE" not in str(e) and "-35" not in str(e):
                print(f"[ERROR] 以太网设备注册失败: {e}")
                libdaq2_exit()
                sys.exit(1)

    device_count = libdaq2_device_get_count()
    if device_count == 0:
        print("\n[ERROR] 未检测到任何 DAQ 设备!")
        libdaq2_exit()
        sys.exit(1)

    device_sn = libdaq2_device_get_sn(0)
    device_daq4211 = DAQ4211(device_sn)
    device_daq4211.device_open()
    print(f"设备 SN: {device_sn}")

    # ---------- 3. 配置 ADC 并执行校准 ----------
    try:
        configure_adc(device_daq4211, adc_cfg, ch_num)
        result = calibration_collect(device_daq4211, adc_cfg, ch_num)

        if result is None:
            sys.exit(1)

        means, total_samples = result

        # ---------- 4. 计算 offset 并写入 ----------
        offsets = [-m for m in means]

        print(f"\n{'='*50}")
        print("校准结果")
        print(f"{'='*50}")
        print(f"总采样点数 (每通道): {total_samples}")
        print()
        print(f"{'通道':>6}  {'电压均值(V)':>15}  {'写入 offset':>15}")
        print("-" * 42)
        for i in range(ch_num):
            print(f"{'CH'+str(i):>6}  {means[i]:15.9f}  {offsets[i]:15.9f}")
        print("-" * 42)

        write_offsets(config_path, raw_config, offsets)
        print(f"\n校准完成! offset 已写入: {config_path}")
        print("后续运行 example_daq4211h_yaml.py 将自动应用新的校准参数。")

    except KeyboardInterrupt:
        print("\n\n用户中断 (Ctrl+C)")
    except Exception as e:
        print(f"\n[ERROR] 校准异常: {e}")
        import traceback
        traceback.print_exc()
    finally:
        print(f"\n{'='*60}")
        print("校准脚本结束")
        print(f"{'='*60}")
        libdaq2_exit()
