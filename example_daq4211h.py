from libdaq2.libdaq2 import *
import sys
import threading
import time

adc_running =True
ch_num=8 #DAQ4211是8通道

def keyboard_wait_thread():
    """键盘监控线程，等待用户按回车停止采样"""
    # 等待用户输入
    input()
    # 通知ADC线程停止
    global adc_running
    adc_running = False
    print("\n正在停止采样...")

def adc_read_thread(device_daq4211:DAQ4211):
    """ADC连续读取线程函数"""
    total_len = 0
    
    print("\n=== 启动ADC连续采样 ===")
    print(f"采样率: 1000Hz, 通道数: {ch_num}")
    print("时间(ms) | 实际读取点数 | 总点数(k) | CH0 平均值(V)")
    print("-" * 60)

    global adc_running
    while adc_running:
        start_time = time.time()
        # 每次读取50ms的数据
        read_len = ch_num * 50
        
        result = device_daq4211.ADC.read_analog_sync(read_len, 100)
        actual_len = len(result)
        total_len += actual_len
        
        elapsed_ms = int((time.time() - start_time) * 1000)
        
        print(f"\r{elapsed_ms:8d} | {actual_len:12d} | {total_len/1000:10.1f}", end="")

        # 计算第一个通道的平均值
        if actual_len > 0:
            ch0_data = device_daq4211.ADC.extractChannelData(result, ch_num, 0)
            if len(ch0_data) > 0:
                avg = sum(ch0_data) / len(ch0_data)
                print(f" | {avg:10.3f}", end="")
        
        sys.stdout.flush()

    # 停止采样
    device_daq4211.ADC.send_command(b"Stop")
    device_daq4211.ADC.send_command(b"StopTask")        
    print("\nADC采样停止")

# ADC的使用范例
def ADC_Example(device_daq4211:DAQ4211):

    print("\n" + "="*50)
    print("ADC 功能示例")
    print("="*50)

    # ADC 量程定义
    RANGE_N75V_P75V = 0   # ±75V
    RANGE_N60V_P60V = 1   # ±60V
    RANGE_N30V_P30V = 2   # ±30V
    RANGE_N15V_P15V = 3   # ±15V

    # 通道带宽定义
    BandWidth_Low  = 0  # 低带宽约25k
    BandWidth_High = 1  # 高带宽约220k

    # --------------------------
    # 1. 配置ADC参数
    # --------------------------
    print("\n1. 配置ADC参数")
    # 设置ADC量程，每个通道可以独立设置不同的量程，但是一次需要设置完所有通道的量程,该例中设置所有通道量程为±75V
    ch_range = [RANGE_N75V_P75V] * 8
    device_daq4211.ADC.set_propertyIntArrary(b"InputRange", ch_range)
    print(f"   通道量程设置: 所有通道 ±75V")
    
    # 设置通道带宽,每个通道可以独立设置不同的带宽，但是一次需要设置完所有通道的量程,该例中设置所有通道为高带宽
    ch_bandwidth = [BandWidth_High] * 8
    device_daq4211.ADC.set_propertyIntArrary(b"BandWidth", ch_bandwidth)
    print(f"   通道带宽设置: 所有通道 高带宽(220k)")

    # --------------------------
    # 2. 单次采样示例
    # --------------------------
    device_daq4211.ADC.set_propertyString(b"SampleMode",b"OneShot") #设置单次采样模式
    device_daq4211.ADC.set_propertyInt(b"Channels",ch_num) #设置使能的通道数
    device_daq4211.ADC.sync_channelsetting() #同步采集卡和libdaq的配置,必须要在设置完所有ADC通道参数后调用
    value=device_daq4211.ADC.single_Sample(ch_num)
    print("ADC Single sample result:")
    for i in range(0,ch_num):
        print("CH:{}, value:{:.6}".format(i,value[i]))

    # --------------------------
    # 3. 连续采样示例
    # --------------------------
    device_daq4211.ADC.set_propertyString(b"SampleMode",b"Continuous")#设置连续采样模式
    device_daq4211.ADC.set_propertyInt(b"Channels",ch_num) #设置使用的通道数
    #设置采样频率 以太网接口1-250k,USB接口1-50K
    device_daq4211.ADC.set_propertyInt(b"Frequency",1000);#采样频率设置为1000
    device_daq4211.ADC.set_propertyInt(b"Cycles",0);#设置采样次数，0为连续不间断采样

    device_daq4211.ADC.sync_channelsetting() #同步采集卡和libdaq的配置,必须要在设置完所有ADC通道参数后,开始采样之前调用
    device_daq4211.ADC.clear_buffer()#开始采样前，清除缓冲区数据
    device_daq4211.ADC.send_command(b"StartTask")#启动采样任务
    device_daq4211.ADC.send_command(b"SoftTrigger")#发送软触发信号, 如果触发源设置为硬件触发, 不需要调用

    # 启动ADC读取线程
    global adc_running
    adc_running = True
    adc_thread = threading.Thread(target=adc_read_thread,args=(device_daq4211,))
    adc_thread.start()
    
    # 启动键盘监控线程
    print("\n按回车键停止连续采样...")
    key_thread = threading.Thread(target=keyboard_wait_thread)
    key_thread.start()
    
    # 等待两个线程结束
    key_thread.join()
    adc_thread.join()

    print("   连续采样完成")

# DIO 的使用范例
def DIO_Example(device_daq4211:DAQ4211):
    print("\n" + "="*50)
    print("DIO 功能示例")
    print("="*50)
    # --------------------------
    # 1. 配置为输入模式，读取端口状态
    # --------------------------
    device_daq4211.DIO.set_propertyInt(b'DIO0_Mode',IO_MODE_IN)
    device_daq4211.DIO.set_propertyInt(b'DIO1_Mode',IO_MODE_IN)
    device_daq4211.DIO.set_propertyInt(b'DIO2_Mode',IO_MODE_IN)
    device_daq4211.DIO.set_propertyInt(b'DIO3_Mode',IO_MODE_IN)

    port_value=device_daq4211.DIO.read_port()
    print("read DIO value")
    for index in range(0,4):
        print("index:{},value:{}".format(index,port_value[index]))

    # --------------------------
    # 2. 配置为输出模式，控制端口输出
    # --------------------------
    device_daq4211.DIO.set_propertyInt(b'DIO0_Mode',IO_MODE_OUT)
    device_daq4211.DIO.set_propertyInt(b'DIO1_Mode',IO_MODE_OUT)
    device_daq4211.DIO.set_propertyInt(b'DIO2_Mode',IO_MODE_OUT)
    device_daq4211.DIO.set_propertyInt(b'DIO3_Mode',IO_MODE_OUT)

    for index in range(0,4):
        device_daq4211.DIO.write_bit(index,0) # 所有DO端口写0

    for index in range(0,4):
        device_daq4211.DIO.write_bit(index,1) # 所有DO端口写1

"""DAC完整功能示例"""
def DAC_Example(device_daq4211:DAQ4211):
    print("\n" + "="*50)
    print("DAC 功能示例")
    print("="*50)
    # --------------------------
    # 1. 单点电压输出
    # --------------------------
    print("单点输出电压5V")
    device_daq4211.DAC.set_value(5)

    # --------------------------
    # 2. 波形输出示例
    # --------------------------
    print("连续输出三角波")
    buffer= [ 0,1,2,3,4,5,4,3,2,1]#输出三角波
    device_daq4211.DAC.set_buf(0, buffer, len(buffer))
    device_daq4211.DAC.set_propertyInt(b"Frequency", 200000)
    device_daq4211.DAC.set_propertyInt("Cycles", 0) #输出周期数,0代表循环连续输出, >0整数代表 输出几个周期后停止
    device_daq4211.DAC.set_propertyString('StopMode', 'Hold'); #'Hold':DAC停止后 维持最后一个值，'Value':DAC 停止后输出指定电压值,由StopValue指定
    device_daq4211.DAC.set_propertyDouble('StopValue', 0)  #DAC停止后的输出电压值, StopMode为Value时有效    
    print("开始输出")
    device_daq4211.DAC.send_command(b"Start") # 启动输出
    time.sleep(1)
    print("停止输出")
    device_daq4211.DAC.send_command(b"Stop") # 停止输出

if __name__ == '__main__':
    print("="*60)
    print("DAQ-4211H 多功能数据采集卡 完整示例程序")
    print("="*60)

    libdaq2_init_dev(DEV_TYPE_ETH|DEV_TYPE_USB) #初始化libdaq库

    version=libdaq2_get_version() # 获取dll库的版本，可选
    #print("dll verson:{}.{}.{},{}".format(version.major_ver,version.minor_ver,version.micro_ver,version.desc_str))
    print(f"\n库版本: {version.major_ver}.{version.minor_ver}.{version.micro_ver}")

    device_count=libdaq2_device_get_count() # 获取扫描到的采集卡设备数量
    if(device_count==0):
        #print("Error! no device attached to PC")
        print("\n错误: 未检测到任何DAQ设备!")
        exit()

    #print("detect {} device attached to PC".format(device_count))
    print(f"\n检测到 {device_count} 个设备")
    
    # 打开第一个设备
    device_sn   = libdaq2_device_get_sn(0) # 默认获取第一个设备的sn号, 也可以直接读取采集卡标签上的SN号
    device_daq4211 = DAQ4211(device_sn) #用采集卡的SN号,构造 DAQ4211 采集卡设备对象
    device_daq4211.device_open() #打开设备
    print(f"设备SN: {device_sn}")

    # 获取设备信息
    device_model=device_daq4211.device_get_model() #获取采集卡型号
    device_name =device_daq4211.device_get_name() #获取采集卡名称
    #print("device sn:{},name:{},model:{}".format(device_sn,device_name,device_model))
    dev_version=device_daq4211.device_get_version()
    #print("device bom:{},pcb:{},fw_ver:{},buildTime:{}".format(dev_version.bom_ver,dev_version.pcb_ver,dev_version.fw_ver_str,dev_version.fw_BuildTime))
    print(f"\n设备信息:")
    print(f"  型号: {device_model}")
    print(f"  名称: {device_name}")
    print(f"  PCB版本: {dev_version.pcb_ver}")
    print(f"  BOM版本: {dev_version.bom_ver}")
    print(f"  固件版本: {dev_version.fw_ver_str.decode('utf-8')}")
    print(f"  编译时间: {dev_version.fw_BuildTime.decode('utf-8')}")
    

    # 运行各个功能示例
    device_daq4211.DAC.set_value(-5) # DAC使用范例,设置-5V电压

    DIO_Example(device_daq4211) #DIO使用范例
    DAC_Example(device_daq4211) #DAC使用范例
    ADC_Example(device_daq4211) #ADC的使用范例

    print("\n" + "="*60)
    print("所有功能示例运行完成!")
    print("="*60)

    libdaq2_exit() #退出python 程序前需要必须要调用
