# DAQ-4211H Python 使用文档

## 概述

本示例程序演示了如何使用 **libdaq2** Python 库操作 **DAQ-4211H（DAQ-4211/4212）** 多功能数据采集卡。库通过 `ctypes` 加载底层 C 动态库（`libdaqlib.so.2`），封装了完整的设备控制与数据采集接口。

支持接口类型：**USB**、**以太网 (ETH)**

---

## 基本参数：
- USB 为全速 USB2.0 接口，最大支持总和 400K 点的数据传输，例如同时使用 8 个 AI 通道连续采样时最大支持 50kHz 采样率， 当同时使用 4 个 AI 通道连续采集时最大支持 100KHz采样率；

- 4211H 为 4211 的高压版本拥有最大 250KSa/s 采样率,±15V/±30V/±60V/±75V 量程；模拟量输出AO 为 12 位分辨率，±10V 量程，1MHz 采样率，支持板载缓存 N 循环输出。

- 8 路 AI, ±15/±30/±60/±75V（最大采样率 250K） ，1 路 AO,4 路 DIO

## 目录结构

```
python/
├── example_daq4211h.py      # 完整功能示例程序（主入口）
├── libdaq2/
│   ├── libdaq2.py           # Python 封装库（所有 API 定义）
│   ├── __init__.py
│   ├── linux-x86_64/        # Linux x86_64 动态库（需解压）
│   │   ├── libdaqlib.so.2
│   │   ├── install.sh
│   │   └── ZishuTech_daq.rules  # USB 权限 udev 规则
│   ├── MS64/                # Windows 64-bit DLL
│   ├── MS32/                # Windows 32-bit DLL
│   ├── linux-arm64.tar.gz   # ARM64 动态库
│   └── linux-arm32.tar.gz   # ARM32 动态库
```

---

## 快速开始

### 1. 环境准备

- Python ≥ 3.10
- DAQ-4211H 设备通过 USB 或以太网连接

### 2. USB 权限配置（Linux 必需）

```bash
# 安装 udev 规则，使普通用户可以访问 USB 设备
sudo cp libdaq2/linux-x86_64/ZishuTech_daq.rules /etc/udev/rules.d/
sudo udevadm control --reload-rules
sudo udevadm trigger
```

重新插拔 USB 设备后生效。

### 3. 提取动态库

```bash
cd libdaq2
tar -xzf linux-x86_64.tar.gz
```

### 4. 运行示例

```bash
python3 example_daq4211h.py
```

---

## 通信接口详解

### 一、库管理 API

| 函数 | 用途 |
|---|---|
| `libdaq2_init_dev(dev_type)` | 初始化库，指定设备类型 |
| `libdaq2_init()` | 初始化库（旧版） |
| `libdaq2_exit()` | 退出库，释放资源（程序结束前必须调用） |
| `libdaq2_get_version()` | 获取库版本号 |
| `libdaq2_scan_device()` | 扫描设备 |
| `libdaq2_set_option(option)` | 设置设备访问模式 |

#### 设备类型常量

```python
DEV_TYPE_UNKNOWN = 0x00
DEV_TYPE_USB     = 0x01   # USB 接口
DEV_TYPE_ETH     = 0x02   # 以太网接口
DEV_TYPE_PCIE    = 0x04   # PCIe 接口
```

多个类型可用 `|` 组合：`DEV_TYPE_ETH | DEV_TYPE_USB`

#### 示例

```python
# 支持 USB 和以太网设备
libdaq2_init_dev(DEV_TYPE_ETH | DEV_TYPE_USB)

# 获取版本
version = libdaq2_get_version()
print(f"库版本: {version.major_ver}.{version.minor_ver}.{version.micro_ver}")

# 退出时释放
libdaq2_exit()
```

---

### 二、设备管理 API

| 方法 / 函数 | 用途 |
|---|---|
| `libdaq2_device_get_count()` | 获取扫描到的设备数量 |
| `libdaq2_device_get_sn(index)` | 获取指定索引设备的 SN 号 |
| `libdaq2_device_add_eth(sn, ip)` | 添加以太网设备 |
| `libdaq2_device_remove(sn)` | 移除设备 |
| `DAQ4211(sn)` | 构造 DAQ-4211H 设备对象 |
| `.device_open()` | 打开设备 |
| `.device_close()` | 关闭设备 |
| `.device_get_model()` | 获取设备型号 |
| `.device_get_name()` | 获取设备名称 |
| `.device_get_version()` | 获取硬件版本信息 |
| `.device_get_status()` | 获取设备状态 |
| `.device_reboot()` | 重启设备 |

#### `hw_version` 结构体字段

| 字段 | 类型 | 说明 |
|---|---|---|
| `pcb_ver` | int | PCB 版本 |
| `bom_ver` | int | BOM 版本 |
| `fw_ver_str` | bytes | 固件版本字符串 |
| `fw_BuildTime` | bytes | 固件编译时间 |

#### 示例

```python
device_count = libdaq2_device_get_count()
if device_count == 0:
    print("未检测到设备")
    exit()

device_sn = libdaq2_device_get_sn(0)
device = DAQ4211(device_sn)
device.device_open()

model = device.device_get_model()
name = device.device_get_name()
version = device.device_get_version()
print(f"型号: {model}, 名称: {name}")
print(f"固件版本: {version.fw_ver_str.decode('utf-8')}")

device.device_close()
```

---

### 三、公共通信模式（所有模块通用）

所有功能模块（ADC、DAC、DIO、CNT）均继承自 `libdaq2_common`，使用统一的属性配置与命令发送接口：

#### 3.1 设置属性

```python
# 字符串属性
set_propertyString(b"PropertyName", b"Value")
set_propertyString("PropertyName", "Value")  # 自动编码

# 整数属性
set_propertyInt(b"PropertyName", 1000)

# 浮点数属性
set_propertyDouble(b"PropertyName", 5.0)

# 整型数组属性（如每个通道独立配置）
set_propertyIntArrary(b"PropertyName", [0, 1, 2, 3])

# 浮点数组属性
set_propertyDoubleArrary(b"PropertyName", [1.0, 2.0, 3.0])
```

#### 3.2 获取属性

```python
value = get_propertyInt(b"PropertyName")
value = get_propertyDouble(b"PropertyName")
value = get_propertyString(b"PropertyName")
values = get_propertyIntArrary(b"PropertyName", size)
values = get_propertyDoubleArrary(b"PropertyName", size)
```

#### 3.3 发送命令

```python
send_command(b"Start")
send_command(b"Stop")
send_command(b"SoftTrigger")
```

---

### 四、ADC（模数转换）接口

`device_daq4211.ADC` — 8路模拟输入通道。

#### 4.1 配置参数

| 属性名 | 类型 | 说明 |
|---|---|---|
| `InputRange` | IntArrary | 每通道量程（见量程常量） |
| `BandWidth` | IntArrary | 每通道带宽（见带宽常量） |
| `SampleMode` | String | `"OneShot"` 单次 / `"Continuous"` 连续 |
| `Channels` | Int | 使能的通道数 |
| `Frequency` | Int | 采样频率（Hz），USB: 1-50k，ETH: 1-250k |
| `Cycles` | Int | 采样次数，0=连续 |

#### 4.2 量程常量

```python
RANGE_N75V_P75V = 0   # ±75V
RANGE_N60V_P60V = 1   # ±60V
RANGE_N30V_P30V = 2   # ±30V
RANGE_N15V_P15V = 3   # ±15V
```

#### 4.3 带宽常量

```python
BandWidth_Low  = 0    # 低带宽 ~25kHz
BandWidth_High = 1    # 高带宽 ~220kHz
```

#### 4.4 ADC 方法

| 方法 | 用途 |
|---|---|
| `sync_channelsetting()` | 同步配置到设备（配置后、采样前必须调用） |
| `single_Sample(channels)` | 单次采样，返回各通道电压值列表 |
| `clear_buffer()` | 清除缓冲区（连续采样前调用） |
| `read_analog_sync(len, timeout_ms)` | 同步读取模拟数据（阻塞） |
| `read_analog(len)` | 非阻塞读取模拟数据 |
| `read_binary_sync(len, timeout_ms)` | 同步读取二进制数据 |
| `read_binary(len)` | 非阻塞读取二进制数据 |
| `extractChannelData(all_data, ch_count, ch_index)` | 从交错数据中提取指定通道数据 |
| `set_channelGainOffset(ch, gain, offset)` | 设置通道增益和偏移校正 |

#### 4.5 单次采样示例

```python
ADC.set_propertyString(b"SampleMode", b"OneShot")
ADC.set_propertyInt(b"Channels", 8)
ADC.sync_channelsetting()
values = ADC.single_Sample(8)
for i in range(8):
    print(f"CH{i}: {values[i]:.6f}V")
```

#### 4.6 连续采样示例

```python
ADC.set_propertyString(b"SampleMode", b"Continuous")
ADC.set_propertyInt(b"Channels", 8)
ADC.set_propertyInt(b"Frequency", 1000)
ADC.set_propertyInt(b"Cycles", 0)          # 连续采样
ADC.sync_channelsetting()
ADC.clear_buffer()
ADC.send_command(b"StartTask")
ADC.send_command(b"SoftTrigger")           # 软触发

# 循环读取
while running:
    data = ADC.read_analog_sync(8 * 50, 100)  # 每次读50ms数据
    ch0 = ADC.extractChannelData(data, 8, 0)  # 提取CH0
    avg = sum(ch0) / len(ch0)
    print(f"CH0 平均: {avg:.3f}V")

# 停止
ADC.send_command(b"Stop")
ADC.send_command(b"StopTask")
```

---

### 五、DAC（数模转换）接口

`device_daq4211.DAC` — 模拟电压输出。

#### 5.1 DAC 方法

| 方法 | 用途 |
|---|---|
| `set_value(voltage)` | 设置单点输出电压（V） |
| `set_buf(channel, buffer, length)` | 设置波形缓冲区（连续输出用） |

#### 5.2 DAC 属性

| 属性名 | 类型 | 说明 |
|---|---|---|
| `Frequency` | Int | 波形输出频率 (Hz) |
| `Cycles` | Int | 输出周期数，0=循环连续输出 |
| `StopMode` | String | `"Hold"`=保持最后值，`"Value"`=输出指定电压 |
| `StopValue` | Double | StopMode=Value 时的停止电压 |

#### 5.3 单点输出示例

```python
DAC.set_value(5.0)      # 输出 5V
DAC.set_value(-5.0)     # 输出 -5V
```

#### 5.4 波形输出示例

```python
# 三角波
buffer = [0, 1, 2, 3, 4, 5, 4, 3, 2, 1]
DAC.set_buf(0, buffer, len(buffer))
DAC.set_propertyInt(b"Frequency", 200000)
DAC.set_propertyInt("Cycles", 0)             # 循环输出
DAC.set_propertyString('StopMode', 'Hold')   # 停止时保持
DAC.set_propertyDouble('StopValue', 0)

DAC.send_command(b"Start")   # 启动输出
time.sleep(1)
DAC.send_command(b"Stop")    # 停止输出
```

---

### 六、DIO（数字 I/O）接口

`device_daq4211.DIO` — 4路数字输入/输出。

#### 6.1 模式常量

```python
IO_MODE_OUT = 0   # 输出模式
IO_MODE_IN  = 1   # 输入模式
IO_MODE_AF  = 2   # 复用功能模式
```

#### 6.2 状态常量

```python
IO_STATE_LO = 0   # 低电平
IO_STATE_HI = 1   # 高电平
```

#### 6.3 DIO 方法

| 方法 | 用途 |
|---|---|
| `get_iocount()` | 获取 IO 口数量 |
| `set_propertyInt(b'DIO0_Mode', mode)` | 配置各引脚模式 |
| `read_bit(index)` | 读取单个引脚状态 |
| `read_port()` | 读取所有引脚状态（返回列表） |
| `write_bit(index, value)` | 写入单个引脚 |
| `write_port(values)` | 写入所有引脚 |
| `set_callback(index, event, fn, param)` | 设置中断回调 |

#### 6.4 输入示例

```python
DIO.set_propertyInt(b'DIO0_Mode', IO_MODE_IN)
DIO.set_propertyInt(b'DIO1_Mode', IO_MODE_IN)
port_value = DIO.read_port()
for i, val in enumerate(port_value):
    print(f"DIO{i}: {val}")
```

#### 6.5 输出示例

```python
DIO.set_propertyInt(b'DIO0_Mode', IO_MODE_OUT)
DIO.write_bit(0, 1)   # DIO0 输出高电平
DIO.write_bit(0, 0)   # DIO0 输出低电平
```

---

### 七、CNT（计数器）接口

`device_daq4211.CNT` — 计数器/频率测量/ PWM 输入。

| 方法 | 用途 |
|---|---|
| `get_value()` | 获取当前计数值 |
| `read_buffer(length)` | 读取缓冲区数据 |
| `clear_buffer()` | 清除缓冲区 |
| `stream_on(on)` | 开启/关闭数据流模式 |
| `set_callback(fn, param)` | 设置回调函数 |
| `to_pwm(count)` | 将计数值转换为 PWM 结构 (freq, duty) |

```python
cnt_value = CNT.get_value()
pwm_val = CNT.to_pwm(cnt_value)
print(f"PWM: freq={pwm_val.freq}, duty={pwm_val.duty}")
```

---

### 八、PWM 接口

`device_daq4211.PWM` — PWM 控制模块（继承通用接口，可通过属性/命令方式配置）。

---

## 完整使用流程

```
1. libdaq2_init_dev(DEV_TYPE_ETH | DEV_TYPE_USB)   # 初始化库
2. libdaq2_device_get_count()                       # 扫描设备
3. libdaq2_device_get_sn(0)                         # 获取 SN
4. DAQ4211(sn)                                      # 构建设备对象
5. device_open()                                    # 打开设备
6. device_get_model() / device_get_name() 等        # 获取设备信息
7. ADC / DAC / DIO 功能操作                         # 数据采集与控制
8. device_close()                                   # 关闭设备
9. libdaq2_exit()                                   # 释放库资源
```

---

## 注意事项

1. **`sync_channelsetting()` 必须在 ADC 参数配置后、采样开始前调用**，该函数将软件配置同步到硬件。
2. **连续采样前必须调用 `clear_buffer()`** 清除残留数据。
3. **程序退出前必须调用 `libdaq2_exit()`**，否则可能造成资源泄漏。
4. **DAC `set_buf` 的缓冲区数据为电压值**（非原始码值）。
5. **软触发**：如果触发源设置为内部软触发（默认），每次启动连续采样后需调用 `send_command(b"SoftTrigger")`；如果使用外部硬件触发则不需要。
6. **超时处理**：`read_analog_sync` 超时返回 `LIBDAQ_ERROR_TIMEOUT = -7`，示例中使用 `warnings.warn` 给出提示。
7. **错误处理**：API 返回非零错误码时，会通过 `parse_error()` 抛出带错误描述的异常。
8. 本项目使用的 Python 语法特性（如 `bytes | bytearray | str` 类型联合）要求 **Python ≥ 3.10**。

---

## 平台支持

| 操作系统 | 架构 | 动态库路径 |
|---|---|---|
| Windows | x64 | `libdaq2/MS64/daqlib2.dll` |
| Windows | x86 | `libdaq2/MS32/daqlib2.dll` |
| Linux | x86_64 | `libdaq2/linux-x86_64/libdaqlib.so.2` |
| Linux | ARM32 | `libdaq2/linux-arm32/libdaqlib.so.2` |
| Linux | ARM64 | `libdaq2/linux-arm64/libdaqlib.so.2` |
