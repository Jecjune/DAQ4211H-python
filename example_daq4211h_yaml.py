#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
DAQ4211H AI 采集 Demo —— 基于 YAML 配置文件
==============================================
功能:
  - 读取当前脚本目录下的 adc_config.yaml 配置文件
  - 若配置文件不存在，自动创建一个带默认值的配置文件
  - 根据配置文件中的参数打开 AI 采集口，进行连续采样

配置文件内容:
  全局: 采样频率 (frequency)、通道数 (channels)、采样模式 (sample_mode)、
        采样次数 (cycles)、每通道每次读取点数 (samples_per_read)
  每通道: 电压量程 (voltage_range)、通道带宽 (bandwidth)、增益/偏置 (gain/offset)
         — 通过 channel_settings 列表独立配置
"""

import copy
import argparse
import json
import os
import socket
import sys
import csv
import threading
import time

import yaml

# libdaq2 必须在路径上
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from libdaq2.libdaq2 import *

# ──────────────────────────────────────────────────
# 全局变量
# ──────────────────────────────────────────────────
adc_running = True

# 默认配置文件名称
CONFIG_FILENAME = "adc_config.yaml"

# 默认配置内容 (与 example_daq4211h.py 中的 ADC_Example 保持一致)
DEFAULT_CONFIG = {
    "adc": {
        "frequency": 1000,
        "channels": 8,
        "sample_mode": "continuous",
        "cycles": 0,
        "samples_per_read": 50,
        "data_save_path": "",        # CSV 保存路径，留空则不保存
        "channel_settings": [
            {"voltage_range": "75V", "bandwidth": "high", "gain": 1.0, "offset": 0.0},
            {"voltage_range": "75V", "bandwidth": "high", "gain": 1.0, "offset": 0.0},
            {"voltage_range": "75V", "bandwidth": "high", "gain": 1.0, "offset": 0.0},
            {"voltage_range": "75V", "bandwidth": "high", "gain": 1.0, "offset": 0.0},
            {"voltage_range": "75V", "bandwidth": "high", "gain": 1.0, "offset": 0.0},
            {"voltage_range": "75V", "bandwidth": "high", "gain": 1.0, "offset": 0.0},
            {"voltage_range": "75V", "bandwidth": "high", "gain": 1.0, "offset": 0.0},
            {"voltage_range": "75V", "bandwidth": "high", "gain": 1.0, "offset": 0.0},
        ],
    }
}

# 电压量程字符串 → 整型常量 的映射
VOLTAGE_RANGE_MAP = {
    "75V": 0,   # RANGE_N75V_P75V
    "60V": 1,   # RANGE_N60V_P60V
    "30V": 2,   # RANGE_N30V_P30V
    "15V": 3,   # RANGE_N15V_P15V
}

# 带宽字符串 → 整型常量 的映射
BANDWIDTH_MAP = {
    "low":  0,   # BandWidth_Low  约 25kHz
    "high": 1,   # BandWidth_High 约 220kHz
}


# ──────────────────────────────────────────────────
# PlotJuggler UDP 数据发送
# ──────────────────────────────────────────────────
def send_plotjuggle_data(plotjuggle_socket, data: dict, ip: str, port: int):
    """将字典数据以 JSON 格式通过 UDP 发送到 PlotJuggler"""
    plotjuggle_socket.sendto(json.dumps(data).encode(), (ip, port))


# ──────────────────────────────────────────────────
# 配置文件读写
# ──────────────────────────────────────────────────
def get_config_path():
    """返回配置文件在本脚本所在目录的完整路径"""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(script_dir, CONFIG_FILENAME)


def create_default_config(config_path):
    """在当前脚本目录下创建默认 YAML 配置文件"""
    with open(config_path, "w", encoding="utf-8") as f:
        yaml.dump(DEFAULT_CONFIG, f, allow_unicode=True, default_flow_style=False, sort_keys=False)
    print(f"[CONFIG] 已创建默认配置文件: {config_path}")


def load_config():
    """加载 YAML 配置文件，若不存在则自动创建默认配置"""
    config_path = get_config_path()
    if not os.path.exists(config_path):
        print(f"[CONFIG] 未找到配置文件，将在当前目录自动生成: {config_path}")
        create_default_config(config_path)

    with open(config_path, "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)

    if config is None:
        config = {}

    adc_cfg = config.get("adc", {})
    defaults_adc = DEFAULT_CONFIG["adc"]

    # 补全缺失的全局字段
    for key in ("frequency", "channels", "sample_mode", "cycles", "samples_per_read", "data_save_path"):
        if key not in adc_cfg:
            adc_cfg[key] = defaults_adc[key]
            print(f"[CONFIG] 配置缺少字段 'adc.{key}'，使用默认值: {adc_cfg[key]}")

    # 补全缺失的通道配置
    if "channel_settings" not in adc_cfg:
        adc_cfg["channel_settings"] = [ch.copy() for ch in defaults_adc["channel_settings"]]
        print(f"[CONFIG] 配置缺少字段 'adc.channel_settings'，使用默认值")
    else:
        ch_list = adc_cfg["channel_settings"]
        while len(ch_list) < 8:
            ch_list.append(defaults_adc["channel_settings"][len(ch_list)].copy())
        adc_cfg["channel_settings"] = ch_list[:8]
        # 补全每个通道缺失的 gain / offset
        for ch_cfg in adc_cfg["channel_settings"]:
            if "gain" not in ch_cfg:
                ch_cfg["gain"] = 1.0
            if "offset" not in ch_cfg:
                ch_cfg["offset"] = 0.0

    # 以太网连接配置 (可选，不存在时使用自动发现)
    eth_cfg = config.get("eth_device", None)

    return adc_cfg, eth_cfg


def validate_config(cfg):
    """校验配置参数的合法性，抛出 ValueError 若非法"""
    # 采样频率 (全局，共享 ADC 时钟)
    freq = cfg["frequency"]
    if not (1 <= freq <= 250000):
        raise ValueError(f"采样频率 frequency 应在 1-250000 之间，当前值: {freq}")

    # 通道数
    channels = cfg["channels"]
    if not (1 <= channels <= 8):
        raise ValueError(f"通道数 channels 应在 1-8 之间，当前值: {channels}")

    # 采样模式
    if cfg["sample_mode"] not in ("oneshot", "continuous"):
        raise ValueError(
            f"无效的采样模式 '{cfg['sample_mode']}'，可选: 'oneshot', 'continuous'"
        )

    # 采样次数
    if cfg["cycles"] < 0:
        raise ValueError(f"采样次数 cycles 应 >= 0，当前值: {cfg['cycles']}")

    # 每通道每次读取点数
    spr = cfg["samples_per_read"]
    if not (1 <= spr <= 50000):
        raise ValueError(
            f"samples_per_read 应在 1-50000 之间，当前值: {spr}"
        )

    # 每通道独立参数校验
    ch_list = cfg["channel_settings"]
    for i, ch_cfg in enumerate(ch_list):
        vr = ch_cfg.get("voltage_range", "")
        if vr not in VOLTAGE_RANGE_MAP:
            raise ValueError(
                f"CH{i} 无效的电压量程 '{vr}'，可选: {list(VOLTAGE_RANGE_MAP.keys())}"
            )
        bw = ch_cfg.get("bandwidth", "")
        if bw not in BANDWIDTH_MAP:
            raise ValueError(
                f"CH{i} 无效的带宽设置 '{bw}'，可选: {list(BANDWIDTH_MAP.keys())}"
            )
        gain = ch_cfg.get("gain", 1.0)
        if not isinstance(gain, (int, float)) or gain <= 0:
            raise ValueError(f"CH{i} gain 必须为正数，当前值: {gain}")
        offset = ch_cfg.get("offset", 0.0)
        if not isinstance(offset, (int, float)):
            raise ValueError(f"CH{i} offset 必须为数字，当前值: {offset}")


# ──────────────────────────────────────────────────
# ADC 操作线程
# ──────────────────────────────────────────────────
def keyboard_wait_thread():
    """按回车键停止采样"""
    input()
    global adc_running
    adc_running = False
    print("\n正在停止采样...")


def adc_read_thread(device_daq4211, cfg, plotjuggle_socket=None, plotjuggle_addr=None, plotjuggle_interval=0.01):
    """ADC 连续读取线程，可选发送数据到 PlotJuggler"""
    ch_num = cfg["channels"]
    samples_per = cfg["samples_per_read"]
    save_path = cfg.get("data_save_path", "")
    total_len = 0
    plotjuggle_last_send = 0.0
    plotjuggle_enabled = plotjuggle_socket is not None and plotjuggle_addr is not None

    # CSV 文件句柄
    csv_file = None
    csv_writer = None
    if save_path:
        csv_file = open(save_path, "w", newline="")
        csv_writer = csv.writer(csv_file)
        header = ["timestamp_ms"] + [f"CH{i}_avg_V" for i in range(ch_num)]
        csv_writer.writerow(header)
        print(f"\n数据保存路径: {save_path}")

    print("\n=== 启动 AI 连续采样 ===")
    print(f"采样频率: {cfg['frequency']} Hz (所有通道统一)")
    print(f"通道数:   {ch_num}")
    print(f"采样模式: {cfg['sample_mode']}")
    print(f"每次每通道读取: {samples_per} 点 ({samples_per / cfg['frequency'] * 1000:.2f}ms)")
    print(f"采样次数: {'连续' if cfg['cycles'] == 0 else cfg['cycles']}")
    if plotjuggle_enabled:
        print(f"PlotJuggler: {plotjuggle_addr[0]}:{plotjuggle_addr[1]} (间隔 {plotjuggle_interval*1000:.0f}ms)")
    print(f"\n通道配置:")
    ch_settings = cfg["channel_settings"]
    for i in range(ch_num):
        bw_str = "高" if BANDWIDTH_MAP[ch_settings[i]["bandwidth"]] == 1 else "低"
        gain = ch_settings[i].get("gain", 1.0)
        offset = ch_settings[i].get("offset", 0.0)
        cal_str = f", gain={gain}, offset={offset}" if (gain != 1.0 or offset != 0.0) else ""
        print(f"  CH{i}: {ch_settings[i]['voltage_range']}, {bw_str}带宽{cal_str}")
    # 构建动态表头
    ch_headers = " | ".join([f"CH{i}(V)" for i in range(ch_num)])
    print(f"\n时间(ms) | 单次读取点数 | 总点数(k) | {ch_headers}")
    print("-" * (45 + ch_num * 10))

    global adc_running
    while adc_running:
        loop_start = time.time()
        read_len = ch_num * samples_per

        result = device_daq4211.ADC.read_analog_sync(read_len, 100)
        actual_len = len(result)
        total_len += actual_len

        elapsed_ms = int((time.time() - loop_start) * 1000)

        print(f"\r{elapsed_ms:8d} | {actual_len:12d} | {total_len / 1000:10.1f}", end="")

        # 计算所有使能通道的平均值
        row_averages = []
        if actual_len > 0:
            for ch in range(ch_num):
                ch_data = device_daq4211.ADC.extractChannelData(result, ch_num, ch)
                if len(ch_data) > 0:
                    avg = sum(ch_data) / len(ch_data)
                    print(f" | {avg:8.3f}", end="")
                    row_averages.append(avg)
                else:
                    print(f" | {'-':>8}", end="")
                    row_averages.append(None)

        sys.stdout.flush()

        # 写入 CSV
        if csv_writer and row_averages:
            csv_writer.writerow([elapsed_ms] + row_averages)

        # 发送到 PlotJuggler (按固定间隔限流)
        if plotjuggle_enabled and row_averages and all(v is not None for v in row_averages):
            now = time.time()
            if now - plotjuggle_last_send >= plotjuggle_interval:
                plotjuggle_last_send = now
                # 电压转为电流
                send_averages = copy.deepcopy(row_averages)
                send_averages[0] = row_averages[0] * (511.0 + 16.5) / 16.5
                # print(f"send_averages[1]: {row_averages[1]}")
                send_averages[1] = (row_averages[1] - 0.016120851453421788) / 50.0 / 0.001 
                pj_data = {f"CH{i}_avg_V": send_averages[i] for i in range(ch_num)}
                pj_data["elapsed_ms"] = elapsed_ms
                send_plotjuggle_data(plotjuggle_socket, pj_data, plotjuggle_addr[0], plotjuggle_addr[1])

    # 停止采样
    device_daq4211.ADC.send_command(b"Stop")
    device_daq4211.ADC.send_command(b"StopTask")
    if csv_file:
        csv_file.close()
    print("\nAI 采样停止")


# ──────────────────────────────────────────────────
# AI 采集主流程 (基于配置文件)
# ──────────────────────────────────────────────────
def ai_acquisition_with_config(device_daq4211, cfg, plotjuggle_socket=None, plotjuggle_addr=None, plotjuggle_interval=0.01):
    """
    根据配置参数配置 ADC 并启动连续采样。
    参数来源: YAML 配置文件 (支持每通道独立配置电压量程和带宽)。

    可选参数:
      plotjuggle_socket:  UDP socket for PlotJuggler
      plotjuggle_addr:   (ip, port) tuple
      plotjuggle_interval: 最小发送间隔 (秒)
    """
    ch_num = cfg["channels"]
    ch_settings = cfg["channel_settings"]

    print("\n" + "=" * 50)
    print("AI 采集配置中...")
    print("=" * 50)

    # 1. 设置每通道量程 (各通道可独立配置)
    ch_range = [VOLTAGE_RANGE_MAP[ch_settings[i]["voltage_range"]] for i in range(8)]
    device_daq4211.ADC.set_propertyIntArrary(b"InputRange", ch_range)
    print(f"  通道量程:")
    for i in range(ch_num):
        print(f"    CH{i}: {ch_settings[i]['voltage_range']}")

    # 2. 设置每通道带宽 (各通道可独立配置)
    ch_bandwidth = [BANDWIDTH_MAP[ch_settings[i]["bandwidth"]] for i in range(8)]
    device_daq4211.ADC.set_propertyIntArrary(b"BandWidth", ch_bandwidth)
    print(f"  通道带宽:")
    for i in range(ch_num):
        bw_str = "高(~220kHz)" if ch_bandwidth[i] == 1 else "低(~25kHz)"
        print(f"    CH{i}: {bw_str}")

    # 3. 每通道增益/偏置校准 (各通道可独立配置)
    for i in range(ch_num):
        gain = ch_settings[i].get("gain", 1.0)
        offset = ch_settings[i].get("offset", 0.0)
        if gain != 1.0 or offset != 0.0:
            device_daq4211.ADC.set_channelGainOffset(i, gain, offset)
    print(f"  通道校准:")
    for i in range(ch_num):
        gain = ch_settings[i].get("gain", 1.0)
        offset = ch_settings[i].get("offset", 0.0)
        if gain != 1.0 or offset != 0.0:
            print(f"    CH{i}: gain={gain}, offset={offset}")
        else:
            print(f"    CH{i}: 默认 (gain=1.0, offset=0.0)")

    # 4. 设置采样模式
    # 4. 设置采样模式
    mode_map = {"oneshot": b"OneShot", "continuous": b"Continuous"}
    mode_bytes = mode_map[cfg["sample_mode"]]
    device_daq4211.ADC.set_propertyString(b"SampleMode", mode_bytes)

    # 5. 设置通道数
    device_daq4211.ADC.set_propertyInt(b"Channels", ch_num)

    # 6. 设置采样频率 (全局，连续模式需要)
    if cfg["sample_mode"] == "continuous":
        device_daq4211.ADC.set_propertyInt(b"Frequency", cfg["frequency"])
        device_daq4211.ADC.set_propertyInt(b"Cycles", cfg["cycles"])

    # 7. 同步配置到采集卡硬件
    device_daq4211.ADC.sync_channelsetting()
    print("  配置同步完成")

    # 8. 单次采样模式: 执行一次采样后直接返回
    if cfg["sample_mode"] == "oneshot":
        print("\n=== 开始单次采样 ===")
        value = device_daq4211.ADC.single_Sample(ch_num)
        print("AI 单次采样结果:")
        for i in range(ch_num):
            print(f"  CH{i}: {value[i]:.6f} V")
        return

    # 9. 连续采样模式
    device_daq4211.ADC.clear_buffer()
    device_daq4211.ADC.send_command(b"StartTask")
    device_daq4211.ADC.send_command(b"SoftTrigger")

    global adc_running
    adc_running = True

    # 启动采样线程和键盘监听线程
    adc_thread = threading.Thread(target=adc_read_thread, args=(device_daq4211, cfg, plotjuggle_socket, plotjuggle_addr, plotjuggle_interval))
    adc_thread.start()

    print("\n按回车键停止连续采样...")
    key_thread = threading.Thread(target=keyboard_wait_thread)
    key_thread.start()

    key_thread.join()
    adc_thread.join()

    print("  连续采样完成")


# ──────────────────────────────────────────────────
# 主入口
# ──────────────────────────────────────────────────
if __name__ == "__main__":
    # ---------- 0. 解析命令行参数 ----------
    parser = argparse.ArgumentParser(
        description="DAQ-4211H AI 采集 Demo (YAML 配置驱动)",
        formatter_class=argparse.RawTextHelpFormatter,
    )
    parser.add_argument(
        "--plotjuggle",
        action="store_true",
        help="启用 PlotJuggler 实时可视化 (UDP JSON)"
    )
    parser.add_argument(
        "--plotjuggle-ip",
        default="127.0.0.1",
        help="PlotJuggler UDP 服务器 IP (默认: 127.0.0.1)"
    )
    parser.add_argument(
        "--plotjuggle-port",
        type=int,
        default=9870,
        help="PlotJuggler UDP 服务器端口 (默认: 9870)"
    )
    parser.add_argument(
        "--plotjuggle-interval",
        type=float,
        default=0.01,
        help="PlotJuggler 最小发送间隔, 秒 (默认: 0.01)"
    )
    args = parser.parse_args()

    print("=" * 60)
    print("DAQ-4211H AI 采集 Demo (YAML 配置驱动)")
    print("=" * 60)

    # ---------- 1. 加载 / 创建配置文件 ----------
    try:
        adc_cfg, eth_cfg = load_config()
        validate_config(adc_cfg)
    except Exception as e:
        print(f"\n[ERROR] 配置文件加载或校验失败: {e}")
        sys.exit(1)

    print(f"\n配置文件: {get_config_path()}")
    print(f"当前配置:")
    for k, v in adc_cfg.items():
        if k == "channel_settings":
            print(f"  {k}:")
            for i, ch in enumerate(v):
                gain = ch.get("gain", 1.0)
                offset = ch.get("offset", 0.0)
                cal = f", gain={gain}, offset={offset}" if (gain != 1.0 or offset != 0.0) else ""
                print(f"    CH{i}: {ch['voltage_range']}, {'高' if BANDWIDTH_MAP[ch['bandwidth']]==1 else '低'}带宽{cal}")
        else:
            print(f"  {k}: {v}")
    print(f"\n以太网设备:")
    if eth_cfg and eth_cfg.get("enabled"):
        print(f"  SN:      {eth_cfg['sn']}")
        print(f"  IP:      {eth_cfg['ip']}")
    else:
        print(f"  未配置，使用自动发现")

    # ---------- 2. 初始化 libdaq 库 ----------
    libdaq2_init_dev(DEV_TYPE_ETH | DEV_TYPE_USB)

    version = libdaq2_get_version()
    print(f"\nlibdaq 库版本: {version.major_ver}.{version.minor_ver}.{version.micro_ver}")

    # ---------- 3. 注册以太网设备 (若配置了则注册) ----------
    if eth_cfg and eth_cfg.get("enabled"):
        sn = eth_cfg["sn"]
        ip = eth_cfg["ip"]
        print(f"\n注册以太网设备: SN={sn}, IP={ip}")
        try:
            libdaq2_device_add_eth(sn, ip)
        except Exception as e:
            err_str = str(e)
            if "DUPLICATE_DEVICE" in err_str or "-35" in err_str:
                print(f"  (设备已注册，跳过)")
            else:
                print(f"[ERROR] 以太网设备注册失败: {e}")
                libdaq2_exit()
                sys.exit(1)

    # ---------- 4. 检测并打开设备 ----------
    device_count = libdaq2_device_get_count()
    if device_count == 0:
        print("\n[ERROR] 未检测到任何 DAQ 设备!")
        libdaq2_exit()
        sys.exit(1)

    print(f"检测到 {device_count} 个设备")

    device_sn = libdaq2_device_get_sn(0)
    device_daq4211 = DAQ4211(device_sn)
    device_daq4211.device_open()
    print(f"设备 SN: {device_sn}")

    # 显示设备信息
    device_model = device_daq4211.device_get_model()
    device_name = device_daq4211.device_get_name()
    dev_version = device_daq4211.device_get_version()
    print(f"\n设备信息:")
    print(f"  型号:     {device_model}")
    print(f"  名称:     {device_name}")
    print(f"  固件版本: {dev_version.fw_ver_str.decode('utf-8')}")
    print(f"  编译时间: {dev_version.fw_BuildTime.decode('utf-8')}")

    # ---------- 5. 初始化 PlotJuggler (可选) ----------
    plotjuggle_socket = None
    plotjuggle_addr = None
    if args.plotjuggle:
        plotjuggle_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        plotjuggle_addr = (args.plotjuggle_ip, args.plotjuggle_port)
        print(f"\nPlotJuggler 已启用: {plotjuggle_addr[0]}:{plotjuggle_addr[1]}")

    # ---------- 6. AI 采集 ----------
    try:
        ai_acquisition_with_config(device_daq4211, adc_cfg,
                                   plotjuggle_socket=plotjuggle_socket,
                                   plotjuggle_addr=plotjuggle_addr,
                                   plotjuggle_interval=args.plotjuggle_interval)
    except KeyboardInterrupt:
        print("\n\n用户中断 (Ctrl+C)")
    except Exception as e:
        print(f"\n[ERROR] AI 采集异常: {e}")
        import traceback
        traceback.print_exc()
    finally:
        if plotjuggle_socket:
            plotjuggle_socket.close()
        print("\n" + "=" * 60)
        print("Demo 结束，正在清理资源...")
        print("=" * 60)
        libdaq2_exit()
