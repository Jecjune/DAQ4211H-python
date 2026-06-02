#!/usr/bin/env python3
# -*- coding: utf-8 -*-

'''
  @file    libdaq2.py
  @author  zishuTech Team, support@zishuech.com, zishutech.taobao.com
  @version V2.13.0
  @date    2026-03-13
  @brief   This file provide all libdaq2 API functions and definitions wrapped for python language.
 
  Copyright (c) 2025 ZishuTech.Co.Ltd. All rights reserved.
  
  change log:
  * 20240409 first release 
  * 20241119 add DAQ7101
  * 20241214 fix linux aarch64 架构判断错误
  * 20241220 add DAQ02XJKJ-7102 
  * 20241231 add API device_add_eth 和device_remove
  * 20250123 add daq4210
  * 20250220 add API dac_set_buf and cnt_stream_on
  * 20250427 add daq4211系列,支持DAQ-4211 DAQ-4212型号
  * 20250601 add daq4312系列,支持DAQ-NET4312 DAQ-USB4312 DAQ-USB4313 DAQ-USB4314型号
  * 20250710 fix libdaq2_device_add_eth and libdaq2_device_remove parse_error
  * 20250828 add daq4420 支持DAQ-NET4421 DAQ-USB4421 DAQ-USB4422 DAQ-USB4424型号
             add daq4340 支持DAQ-NET4340 DAQ-USB4340 DAQ-USB4341 DAQ-USB4342型号  
  * 20250904 add API set_channelGainOffset
  * 20250917 add daq4511
  * 20260313 add API libdaq2_init_dev
'''
__author__ = 'ZhisuTech'

import ctypes
from itertools import cycle
import warnings
from ctypes import byref
import platform
import os
# detect python version
architecture=platform.architecture()

#  load dll
_dir=os.path.dirname(os.path.abspath(__file__))
if(platform.system()=='Windows'):
    if(architecture[0] == '64bit'):
        _dll_path = os.path.join(_dir,'MS64/daqlib2.dll')
    else:
        _dll_path = os.path.join(_dir,'MS32/daqlib2.dll')
elif(platform.system()=='Linux'):
    if (platform.machine() == 'x86_64'):
        _dll_path = os.path.join(_dir,'linux-x86_64/libdaqlib.so.2')
    elif (platform.machine() == 'arm32'):
        _dll_path = os.path.join(_dir,'linux-arm32/libdaqlib.so.2')
    elif (platform.machine() == 'aarch64'):
        _dll_path = os.path.join(_dir,'linux-arm64/libdaqlib.so.2')        
else:
    print('os not support')

_daqdll = ctypes.cdll.LoadLibrary(_dll_path)

# API for library
_libdaq2_init = _daqdll.libdaq2_init
_libdaq2_init_dev = _daqdll.libdaq2_init_dev
_libdaq2_exit = _daqdll.libdaq2_exit
_libdaq2_scan_device = _daqdll.libdaq2_scan_device
_libdaq2_set_option  = _daqdll.libdaq2_set_option
_libdaq2_get_version = _daqdll.libdaq2_get_version

# Error relate API, python默认函数返回值是c_int型,不是c_int需要设置restype
_libdaq2_get_error_desc = _daqdll.libdaq2_get_error_desc
_libdaq2_get_error_desc.restype=ctypes.c_char_p

_libdaq2_get_error_str  = _daqdll.libdaq2_get_error_str
_libdaq2_get_error_str.restype=ctypes.c_char_p

# common API
_libdaq2_send_command = _daqdll.libdaq2_send_command
_libdaq2_set_propertyString = _daqdll.libdaq2_set_propertyString
_libdaq2_get_propertyString = _daqdll.libdaq2_get_propertyString
_libdaq2_set_propertyDouble = _daqdll.libdaq2_set_propertyDouble
_libdaq2_get_propertyDouble = _daqdll.libdaq2_get_propertyDouble
_libdaq2_set_propertyInt = _daqdll.libdaq2_set_propertyInt
_libdaq2_get_propertyInt = _daqdll.libdaq2_get_propertyInt
_libdaq2_set_propertyDoubleArrary = _daqdll.libdaq2_set_propertyDoubleArrary
_libdaq2_get_propertyDoubleArrary = _daqdll.libdaq2_get_propertyDoubleArrary
_libdaq2_set_propertyIntArrary = _daqdll.libdaq2_set_propertyIntArrary
_libdaq2_get_propertyIntArrary = _daqdll.libdaq2_get_propertyIntArrary

# API for devices
_libdaq2_device_get_version = _daqdll.libdaq2_device_get_version
_libdaq2_device_get_count = _daqdll.libdaq2_device_get_count
_libdaq2_device_get_sn = _daqdll.libdaq2_device_get_sn
_libdaq2_device_get_name = _daqdll.libdaq2_device_get_name
_libdaq2_device_get_model = _daqdll.libdaq2_device_get_model
_libdaq2_device_get_status = _daqdll.libdaq2_device_get_status
_libdaq2_device_reboot = _daqdll.libdaq2_device_reboot
_libdaq2_device_open = _daqdll.libdaq2_device_open
_libdaq2_device_close = _daqdll.libdaq2_device_close
_libdaq2_device_add_eth = _daqdll.libdaq2_device_add_eth
_libdaq2_device_remove = _daqdll.libdaq2_device_remove

# API for DIO
#typedef void(*pfn_dio_callback)(unsigned char ioIndex, unsigned char io_state,void* userParam);
pfn_dio_callback=ctypes.CFUNCTYPE(None,ctypes.c_uint8,ctypes.c_uint8,ctypes.c_void_p)

_libdaq2_dio_get_iocount=_daqdll.libdaq2_dio_get_iocount
_libdaq2_dio_write_bit = _daqdll.libdaq2_dio_write_bit
_libdaq2_dio_write_port = _daqdll.libdaq2_dio_write_port
_libdaq2_dio_read_bit = _daqdll.libdaq2_dio_read_bit
_libdaq2_dio_read_port = _daqdll.libdaq2_dio_read_port
_libdaq2_dio_set_callback = _daqdll.libdaq2_dio_set_callback


# API for DAC
_libdaq2_dac_set_value=_daqdll.libdaq2_dac_set_value
_libdaq2_dac_set_buf=_daqdll.libdaq2_dac_set_buf

# API for ADC
_libdaq2_adc_sync_channelsetting = _daqdll.libdaq2_adc_sync_channelsetting
_libdaq2_adc_single_Sample  = _daqdll.libdaq2_adc_single_Sample
_libdaq2_adc_clear_buffer  = _daqdll.libdaq2_adc_clear_buffer
_libdaq2_adc_resize_buffer = _daqdll.libdaq2_adc_resize_buffer
_libdaq2_adc_read_analog = _daqdll.libdaq2_adc_read_analog
_libdaq2_adc_read_binary = _daqdll.libdaq2_adc_read_binary
_libdaq2_adc_read_raw = _daqdll.libdaq2_adc_read_raw
_libdaq2_adc_read_analog_sync = _daqdll.libdaq2_adc_read_analog_sync
_libdaq2_adc_read_binary_sync = _daqdll.libdaq2_adc_read_binary_sync
_libdaq2_adc_extract_ChannelAnalogData = _daqdll.libdaq2_adc_extract_ChannelAnalogData
_libdaq2_adc_extract_ChannelBinaryData = _daqdll.libdaq2_adc_extract_ChannelBinaryData
_libdaq2_adc_set_channelGainOffset =_daqdll.libdaq2_adc_set_channelGainOffset
# API for Counter
#typedef void(*pfn_cnt_callback)(unsigned char event,void* userParam);
pfn_cnt_callback=ctypes.CFUNCTYPE(None,ctypes.c_int8,ctypes.c_void_p)

_libdaq2_cnt_get_value=_daqdll.libdaq2_cnt_get_value
_libdaq2_cnt_read_buffer =_daqdll.libdaq2_cnt_read_buffer
_libdaq2_cnt_clear_buffer=_daqdll.libdaq2_cnt_clear_buffer
_libdaq2_cnt_set_callback=_daqdll.libdaq2_cnt_set_callback
_libdaq2_cnt_to_pwm=_daqdll.libdaq2_cnt_to_pwm
_libdaq2_cnt_stream_on = _daqdll.libdaq2_cnt_stream_on

class dll_version_c(ctypes.Structure):
    _fields_ = [("major_ver", ctypes.c_int),
                ("minor_ver",ctypes.c_int), 
                ('micro_ver',ctypes.c_int),
                ('str',ctypes.c_char_p)]

class hw_version_c(ctypes.Structure):
    _fields_ = [("pcb_ver", ctypes.c_uint8),
                ("bom_ver",ctypes.c_uint8), 
                ('fw_ver',ctypes.c_uint8*4),
                ('fw_ver_str',ctypes.c_char_p),
                ('fw_BuildTime',ctypes.c_char_p)] 


class pwm_c(ctypes.Structure):
    _fields_=[("freq",ctypes.c_float),
              ("duty",ctypes.c_float) ]

'''
    libdaq2 wrapped definition
'''
LIBDAQ_ERROR_TIMEOUT =  -7

# libdaq access mode
LIBDAQ_ACCESS_MODE_DEV_NAME_SN_BOTH =0x00  #defaut，both device name and SN can bt used 
LIBDAQ_ACCESS_MODE_DEV_NAME_ONLY    =0x01  #only device name can bt used  
LIBDAQ_ACCESS_MODE_DEV_SN_ONLY      =0x02  #only device SN can bt used 

DEV_TYPE_UNKNOWN =0x00
DEV_TYPE_USB  =0x01
DEV_TYPE_ETH  =0x02
DEV_TYPE_PCIE =0x04

# iomode 
IO_STATE_LO=0
IO_STATE_HI=1
IO_STATE_HZ= 2 #high impedance
IO_STATE_UNKNOWN=3

IO_EVENT_RISING=0
IO_EVENT_FALLING=1
IO_EVENT_ANY=2

IO_MODE_OUT=0 #output
IO_MODE_IN =1 #input
IO_MODE_AF =2 #alternative funciton

class hw_version:
    pcb_ver=0
    bom_ver=0
    fw_ver=0
    fw_ver_str=0      
    fw_BuildTime=0

class dll_version:
    major_ver=0
    minor_ver=0
    micro_ver=0
    desc_str=0

class pwm:
    def __init__(self,_freq, _duty):
        self.freq=_freq
        self.duty=_duty

def parse_error(error_code:int):
    if (error_code !=0):
        rst= _libdaq2_get_error_desc(ctypes.c_int(error_code))
        error_desc=ctypes.string_at(rst)

        rst= _libdaq2_get_error_str(ctypes.c_int(error_code))
        error_str=ctypes.string_at(rst)

        raise Exception("error code: {},{},{}".format(error_code, error_str,error_desc))

def libdaq2_init():
    """
	libdaq2 init function, must be call before call any API 
	Args: None
	Returns: None
	Raises: None
	"""
    error_code = _libdaq2_init()
    parse_error(error_code)

def libdaq2_init_dev(dev):
    """
	libdaq2 init function, must be call before call any API 
	Args: None
	Returns: None
	Raises: None
	"""
    error_code = _libdaq2_init_dev(dev)
    parse_error(error_code)

def libdaq2_exit():
    """
    libdaq2 library exit, called before exit application to release resource
	Args: None
	Returns: None
	"""
    _libdaq2_exit()

def libdaq2_scan_device():
    """
    scan the device
	Args: None
	Returns: None
	"""
    error_code=_libdaq2_scan_device()
    parse_error(error_code)

def libdaq2_set_option(option):
    """
	set libdaq access mode
	Args: option, 
        LIBDAQ_ACCESS_MODE_DEV_NAME_SN_BOTH : both device name and SN can bt used 
        LIBDAQ_ACCESS_MODE_DEV_NAME_ONLY : only device name can bt used  
        LIBDAQ_ACCESS_MODE_DEV_SN_ONLY   : only device SN can bt used 
	Returns: None
	"""
    _libdaq2_set_option(option)

def libdaq2_get_version():
    """
	get libdaq2 dll library version
	Args: None
	Returns: dll_version
	"""
    _dll_version_c=dll_version_c() 
    _libdaq2_get_version(ctypes.byref(_dll_version_c))

    _dll_version = dll_version()
    _dll_version.major_ver=_dll_version_c.major_ver
    _dll_version.minor_ver=_dll_version_c.minor_ver
    _dll_version.micro_ver=_dll_version_c.micro_ver
    _dll_version.desc_str=ctypes.string_at(_dll_version_c.str)

    return _dll_version

# device manage struct and API definition

def libdaq2_device_get_count():
    """
	get DAQ device count attached to PC 
	Args: None
	Returns: int Type, daq device count
	"""
    return _libdaq2_device_get_count()

def libdaq2_device_get_sn(index):
    """
	get DAQ device name, 
	Args: 	device index 
	Returns: device_sn, bytesArray
	Raises: None
	"""
    device_sn = ctypes.create_string_buffer(b'0', 32) # default max device name length is 32
    error_code = _libdaq2_device_get_sn(index, ctypes.byref(device_sn), 32)
    parse_error(error_code)

    return str(device_sn.value, "utf-8")


def libdaq2_device_add_eth(device_sn,ip):
    """
	add eth device to libdaq2,
	Args: 	device_sn and ip 
	Returns: error code
	Raises: None
	"""

    if not isinstance(device_sn, (bytes,bytearray,str)):
        raise TypeError("device_sn type must be bytes|bytearray|str")
    elif isinstance(device_sn, (str)):
        _device_sn=device_sn.encode('utf-8') 
    else: 
        _device_sn=device_sn

    if not isinstance(ip, (bytes,bytearray,str)):
        raise TypeError("ip type must be bytes|bytearray|str")
    elif isinstance(ip, (str)):
        _ip=ip.encode('utf-8') 
    else: 
        _ip=ip

    error_code = _libdaq2_device_add_eth(_device_sn,_ip)
    parse_error(error_code)

def libdaq2_device_remove(device_sn):
    """
	remove device from libdaq2
	Args: 	device_sn 
	Returns: error code
	Raises: None
	"""
    if not isinstance(device_sn, (bytes,bytearray,str)):
        raise TypeError("device_sn type must be bytes|bytearray|str")
    elif isinstance(device_sn, (str)):
        _device_sn=device_sn.encode('utf-8') 
    else: 
        _device_sn=device_sn
		
    error_code = _libdaq2_device_remove(_device_sn)
    parse_error(error_code)

# common API
# device_open function must use device sn as arguement
class libdaq2_device(object):
    def __init__(self, device_sn):
        if not isinstance(device_sn, (bytes,bytearray,str)):
            raise TypeError("device_sn type must be bytes|bytearray|str")
        elif isinstance(device_sn, (str)):
            _device_sn=device_sn.encode('utf-8') 
        else: 
            _device_sn=device_sn
    
        self.__device_sn = _device_sn
    
    def device_get_version(self):
        """
        get DAQ decice version
        Args: 	device_name
                version
        Returns: hw_version
        Raises: None
        """
        _hw_version_c=hw_version_c() 
        error_code = _libdaq2_device_get_version(self.__device_sn, ctypes.byref(_hw_version_c))

        _hw_version=hw_version()
        _hw_version.pcb_ver=_hw_version_c.pcb_ver
        _hw_version.bom_ver=_hw_version_c.bom_ver
        _hw_version.fw_ver = _hw_version_c.fw_ver
        _hw_version.fw_ver_str=ctypes.string_at(_hw_version_c.fw_ver_str)
        _hw_version.fw_BuildTime=ctypes.string_at(_hw_version_c.fw_BuildTime)

        parse_error(error_code)

        return _hw_version

    def device_get_name(self):
        """
        get DAQ device name, 
        Args: 	device_sn
        Returns: device_name
        Raises: None
        """
        device_name = ctypes.create_string_buffer(b'0', 32) # default max device name length is 32
        error_code = _libdaq2_device_get_name(self.__device_sn, ctypes.byref(device_name), 32)
        parse_error(error_code)

        return str(device_name.value, "utf-8")#bytes转为Str

    def device_get_model(self):
        """
        get DAQ device model, 
        Args: 	device_name_sn
        Returns: device_model
        Raises: None
        """
        device_model = ctypes.create_string_buffer(b'0', 32) # default max device name length is 32
        error_code = _libdaq2_device_get_model(self.__device_sn, ctypes.byref(device_model), 32)
        parse_error(error_code)

        return str(device_model.value, "utf-8") 

    def device_get_status(self):
        """
        get device status, 
        Args: 	 device_name_sn
        Returns: int,device status
        Raises: None
        """
        return  _libdaq2_device_get_status(self.__device_sn)

    def device_reboot(self):
        """
        reboot device, 
        Args: 	 device_name_sn
        Returns: None
        Raises: None
        """
        error_code=_libdaq2_device_reboot(self.__device_sn)
        parse_error(error_code)

    def device_open(self):
        """
        open device, 
        Args: 	 device_sn
        Returns: None
        Raises: None
        """
        error_code=_libdaq2_device_open(self.__device_sn)
        parse_error(error_code)

    def device_close(self):
        """
        close device, 
        Args: 	 device_name_sn
        Returns: None
        Raises: None
        """
        error_code=_libdaq2_device_close(self.__device_sn)
        parse_error(error_code)

class libdaq2_common(object):
    def __init__(self, device_name_sn:bytes, module_name:bytes):
        self.__device_name_sn = device_name_sn
        self.__module_name = module_name

    def send_command(self,cmd:bytes|bytearray|str):
        if not isinstance(cmd, (bytes,bytearray,str)):
            raise TypeError("cmd type must be bytes|bytearray|str")
        elif isinstance(cmd, (str)):
            _cmd=cmd.encode('utf-8') 
        else: 
            _cmd=cmd

        error_code =_libdaq2_send_command(self.__device_name_sn,self.__module_name,_cmd)
        parse_error(error_code)

    def set_propertyString(self,property:bytes|str,strValue:bytes|str):
        if not isinstance(property, (bytes,bytearray,str)):
            raise TypeError("cmd type must be bytes|bytearray|str")
        elif isinstance(property, (str)):
            _property=property.encode('utf-8') 
        else: 
            _property=property
    
        if not isinstance(strValue, (bytes,bytearray,str)):
            raise TypeError("cmd type must be bytes|bytearray|str")
        elif isinstance(strValue, (str)):
            _strValue=strValue.encode('utf-8') 
        else: 
            _strValue=strValue

        error_code =_libdaq2_set_propertyString(self.__device_name_sn,self.__module_name,_property,_strValue)
        parse_error(error_code)

    def get_propertyString(self,property:bytes|str):
        if not isinstance(property, (bytes,bytearray,str)):
            raise TypeError("cmd type must be bytes|bytearray|str")
        elif isinstance(property, (str)):
            _property=property.encode('utf-8') 
        else:
            _property=property
    
        strValue = ctypes.create_string_buffer(b'0', 255) # default max device name length is 255
        error_code =_libdaq2_get_propertyString(self.__device_name_sn,self.__module_name,_property,ctypes.byref(strValue),255)
        parse_error(error_code)
        return str(strValue.value, "utf-8")

    def set_propertyDouble(self,property:bytes|str,value:float):
        if not isinstance(property, (bytes,bytearray,str)):
            raise TypeError("cmd type must be bytes|bytearray|str")
        elif isinstance(property, (str)):
            _property=property.encode('utf-8')
        else: 
            _property=property

        error_code =_libdaq2_set_propertyDouble(self.__device_name_sn,self.__module_name,_property,ctypes.c_double(value))
        parse_error(error_code)

    def get_propertyDouble(self,property:bytes|str):
        if not isinstance(property, (bytes,bytearray,str)):
            raise TypeError("cmd type must be bytes|bytearray|str")
        elif isinstance(property, (str)):
            _property=property.encode('utf-8') 
        else: 
            _property=property

        doubleValue = ctypes.c_double(0)
        error_code =_libdaq2_get_propertyDouble(self.__device_name_sn,self.__module_name,_property,ctypes.byref(doubleValue))
        parse_error(error_code)
        return doubleValue.value

    def set_propertyInt(self,property:bytes|str,value:int):
        if not isinstance(property, (bytes,bytearray,str)):
            raise TypeError("cmd type must be bytes|bytearray|str")
        elif isinstance(property, (str)):
            _property=property.encode('utf-8') 
        else: 
            _property=property

        error_code =_libdaq2_set_propertyInt(self.__device_name_sn,self.__module_name,_property,ctypes.c_int(value))
        parse_error(error_code)

    def get_propertyInt(self,property:bytes|str):
        if not isinstance(property, (bytes,bytearray,str)):
            raise TypeError("cmd type must be bytes|bytearray|str")
        elif isinstance(property, (str)):
            _property=property.encode('utf-8') 
        else: 
            _property=property

        intValue = ctypes.c_int(0)
        error_code =_libdaq2_get_propertyInt(self.__device_name_sn,self.__module_name,_property,ctypes.byref(intValue))
        parse_error(error_code)
        return intValue.value

    def set_propertyDoubleArrary(self,property:bytes|str,arrayValue:list[float]):
        if not isinstance(property, (bytes,bytearray,str)):
            raise TypeError("cmd type must be bytes|bytearray|str")
        elif isinstance(property, (str)):
            _property=property.encode('utf-8') 
        else: 
            _property=property

        if not isinstance(arrayValue, list):
            raise TypeError("arrayValue type must be list")
        
        arraysize=len(arrayValue)
        type_c_double_array=ctypes.c_double * arraysize
        _arrayValue=type_c_double_array(*arrayValue) # 操作符 * 展开参数 

        error_code =_libdaq2_set_propertyDoubleArrary(self.__device_name_sn,self.__module_name,_property,ctypes.byref(_arrayValue),arraysize)
        parse_error(error_code)

    def get_propertyDoubleArrary(self,property:bytes|str,size:int):
        if not isinstance(property, (bytes,bytearray,str)):
            raise TypeError("cmd type must be bytes|bytearray|str")
        elif isinstance(property, (str)):
            _property=property.encode('utf-8') 
        else: 
            _property=property

        if(size <=0):
            raise ValueError("size must positive integer value")
        
        type_c_double_array=ctypes.c_double *size
        _ArraryValue = type_c_double_array()
        error_code =_libdaq2_get_propertyDoubleArrary(self.__device_name_sn,self.__module_name,_property,ctypes.byref(_ArraryValue),ctypes.c_int(size))
        parse_error(error_code)
        return list(_ArraryValue)

    def set_propertyIntArrary(self,property:bytes|str,arrayValue:list[int]):
        if not isinstance(property, (bytes,bytearray,str)):
            raise TypeError("cmd type must be bytes|bytearray|str")
        elif isinstance(property, (str)):
            _property=property.encode('utf-8')
        else: 
            _property=property

        if not isinstance(arrayValue, list):
            raise TypeError("arrayValue type must be list")
        
        arraysize=len(arrayValue)
        type_c_int_array=ctypes.c_int * arraysize
        _arrayValue=type_c_int_array(*arrayValue) # 操作符 * 展开参数 

        error_code =_libdaq2_set_propertyIntArrary(self.__device_name_sn,self.__module_name,_property,ctypes.byref(_arrayValue),arraysize)
        parse_error(error_code)

    def get_propertyIntArrary(self,property:bytes|str,size:int):
        if not isinstance(property, (bytes,bytearray,str)):
            raise TypeError("cmd type must be bytes|bytearray|str")
        elif isinstance(property, (str)):
            _property=property.encode('utf-8')
        else: 
            _property=property

        if(size <=0):
            raise ValueError("size must positive integer value")
        
        type_c_int_array=ctypes.c_int *size
        _ArraryValue = type_c_int_array()
        error_code =_libdaq2_get_propertyIntArrary(self.__device_name_sn,self.__module_name,_property,ctypes.byref(_ArraryValue),ctypes.c_int(size))
        parse_error(error_code)
        return list(_ArraryValue)

class libdaq2_dio(libdaq2_common):
    def __init__(self, device_name_sn:bytes, module_name:bytes):
        libdaq2_common.__init__(self,device_name_sn,module_name)
        self.__device_name_sn = device_name_sn
        self.__module_name = module_name

    def get_iocount(self):
        iocount=ctypes.c_uint8(0)
        error_code=_libdaq2_dio_get_iocount(self.__device_name_sn,self.__module_name,ctypes.byref(iocount))
        parse_error(error_code)
        return iocount.value

    def write_bit(self,ioIndex:int,BitVal:int):
        if not isinstance(ioIndex, int):
            raise TypeError("ioIndex  type must be int")

        if not isinstance(BitVal, int):
            raise TypeError("BitVal  type must be int")
        _BitVal=ctypes.c_uint8(BitVal)
        error_code=_libdaq2_dio_write_bit(self.__device_name_sn, self.__module_name, ioIndex, _BitVal)
        parse_error(error_code)

    def write_port(self,PortVal:list[int]):
        if not isinstance(PortVal, list):
            raise TypeError("PortVal  type must be list")

        type_c_uint8_array=ctypes.c_uint8 * len(PortVal)
        _PortVal=type_c_uint8_array(*PortVal) # 操作符 * 展开参数 
        error_code=_libdaq2_dio_write_port(self.__device_name_sn,self.__module_name,ctypes.byref(_PortVal))
        parse_error(error_code)
        
    def read_bit(self,ioIndex:int):
        BitVal=ctypes.c_uint8(0)
        error_code=_libdaq2_dio_read_bit(self.__device_name_sn,self.__module_name,ioIndex,ctypes.byref(BitVal))
        parse_error(error_code)
        return BitVal.value
        
    def read_port(self)->list:
        io_count=self.get_iocount()
        type_c_uint8_array=ctypes.c_uint8*io_count
        _PortVal=type_c_uint8_array()
        error_code=_libdaq2_dio_read_port(self.__device_name_sn,self.__module_name,ctypes.byref(_PortVal))
        parse_error(error_code)
        return list(_PortVal)
    
    #DLL_API int DLL_CALL libdaq2_dio_set_callback(unsigned char ioIndex,unsigned char io_event,pfn_dio_callback fn_callback,void* userParam);
    def set_callback(self,ioIndex,io_event,fn_callback,userParam):
        error_code=_libdaq2_dio_set_callback(self.__device_name_sn,self.__module_name,ctypes.c_uint8(ioIndex),ctypes.c_uint8(io_event),pfn_dio_callback(fn_callback),ctypes.byref(userParam))
        parse_error(error_code)

class libdaq2_dac(libdaq2_common):
    def __init__(self, device_name_sn:bytes, module_name:bytes):
        libdaq2_common.__init__(self,device_name_sn,module_name)
        self.__device_name_sn = device_name_sn
        self.__module_name = module_name

    def set_value(self,value:float):
        _value = ctypes.c_double(value)
        error_code =_libdaq2_dac_set_value(self.__device_name_sn,self.__module_name,_value)
        parse_error(error_code)

    def set_buf(self,channel:int,buf:list[float],buflen:int):
        if not isinstance(buf, list):
            raise TypeError("buf type must be list")

        type_c_double_array=ctypes.c_double * len(buf)
        _buf=type_c_double_array(*buf) # 操作符 * 展开参数 
        error_code=_libdaq2_dac_set_buf(self.__device_name_sn,self.__module_name,channel,ctypes.byref(_buf),buflen)
        parse_error(error_code)

class libdaq2_adc(libdaq2_common):
    def __init__(self, device_name_sn:bytes, module_name:bytes):
        libdaq2_common.__init__(self,device_name_sn,module_name)
        self.__device_name_sn = device_name_sn
        self.__module_name = module_name

    def sync_channelsetting(self):
        error_code=_libdaq2_adc_sync_channelsetting(self.__device_name_sn,self.__module_name)
        parse_error(error_code)

    def single_Sample(self,size:int)->list:
        type_double_arrary=ctypes.c_double*size # uint8 array,
        result_buf=type_double_arrary(0)
        error_code=_libdaq2_adc_single_Sample(self.__device_name_sn,self.__module_name, ctypes.byref(result_buf),size)
        parse_error(error_code)
        return list(result_buf)

    def clear_buffer(self):
        error_code=_libdaq2_adc_clear_buffer(self.__device_name_sn,self.__module_name)
        parse_error(error_code)

    def resize_buffer(self,newsize:int):
        error_code=_libdaq2_adc_resize_buffer(self.__device_name_sn,self.__module_name,newsize)
        parse_error(error_code)

    def read_analog(self,datalen:int):
        actual_len=ctypes.c_uint(0)
        type_double_arrary=ctypes.c_double*datalen # double array,
        data_buf=type_double_arrary(0)

        error_code=_libdaq2_adc_read_analog(self.__device_name_sn,self.__module_name, ctypes.byref(data_buf), ctypes.c_uint(datalen), ctypes.byref(actual_len))
        parse_error(error_code)
        result=list(data_buf[0:actual_len.value])
        return result

    def read_analog_sync(self,datalen:int,timeout:int)->list:
        actual_len=ctypes.c_uint(0)
        type_double_arrary=ctypes.c_double*datalen # double array,
        data_buf=type_double_arrary(0)

        error_code=_libdaq2_adc_read_analog_sync(self.__device_name_sn,self.__module_name, ctypes.byref(data_buf), ctypes.c_uint(datalen), ctypes.byref(actual_len),ctypes.c_int(timeout))
        if(error_code == LIBDAQ_ERROR_TIMEOUT):
            warnings.warn("read_analog_sync timeout, may be occur error")
        else:
            parse_error(error_code)
        result=list(data_buf[0:actual_len.value])
        return result

    def read_binary(self,datalen:int)->list:
        actual_len=ctypes.c_uint(0)
        type_int_arrary=ctypes.c_int*datalen  # int array
        data_buf=type_int_arrary(0)

        error_code=_libdaq2_adc_read_binary(self.__device_name_sn,self.__module_name, ctypes.byref(data_buf), ctypes.c_uint(datalen), ctypes.byref(actual_len))
        parse_error(error_code)

        result=list(data_buf[0:actual_len.value])
        return result

    def read_binary_sync(self,datalen:int,timeout:int) ->list:
        actual_len=ctypes.c_uint(0)
        type_int_arrary=ctypes.c_int*datalen  # int array
        data_buf=type_int_arrary(0)

        error_code=_libdaq2_adc_read_binary_sync(self.__device_name_sn,self.__module_name, ctypes.byref(data_buf), ctypes.c_uint(datalen), ctypes.byref(actual_len),ctypes.c_int(timeout))
        if(error_code == LIBDAQ_ERROR_TIMEOUT):
            warnings.warn("read_binary_sync timeout, may be occur error")
        else:
            parse_error(error_code)

        result=list(data_buf[0:actual_len.value])
        return result

    def extractChannelData(self,all_data:list, ch_listlen:int,ch_index:int):
        all_datalen=len(all_data)
        ch_data=all_data[ch_index:all_datalen:ch_listlen]
        return ch_data

    def set_channelGainOffset(self,channel:int,gain:float,offset:float):
        error_code=_libdaq2_adc_set_channelGainOffset(self.__device_name_sn,self.__module_name,ctypes.c_uint8(channel),ctypes.c_double(gain),ctypes.c_double(offset))
        parse_error(error_code)

class libdaq2_cnt(libdaq2_common):
    def __init__(self, device_name_sn:bytes, module_name:bytes):
        libdaq2_common.__init__(self,device_name_sn,module_name)
        self.__device_name_sn = device_name_sn
        self.__module_name = module_name

    def get_value(self)->int:
        cnt_value=ctypes.c_int(0)
        error_code= _libdaq2_cnt_get_value(self.__device_name_sn,self.__module_name,ctypes.byref(cnt_value))
        parse_error(error_code)
        return cnt_value.value

    def stream_on(self,on:int):
        error_code= _libdaq2_cnt_stream_on(self.__device_name_sn,self.__module_name,on)
        parse_error(error_code)

    def read_buffer(self,datalen:int)->list:
        actual_len=ctypes.c_uint(0)
        type_int_arrary=ctypes.c_int*datalen  # int array
        data_buf=type_int_arrary(0)

        error_code=_libdaq2_cnt_read_buffer(self.__device_name_sn,self.__module_name, ctypes.byref(data_buf), ctypes.c_uint(datalen), ctypes.byref(actual_len))
        parse_error(error_code)

        result=list(data_buf[0:actual_len.value])
        return result

    def clear_buffer(self):
        error_code= _libdaq2_cnt_clear_buffer(self.__device_name_sn,self.__module_name)
        parse_error(error_code)

    def set_callback(self,fn_callback,userParam):
        error_code=_libdaq2_cnt_set_callback(self.__device_name_sn,self.__module_name,pfn_cnt_callback(fn_callback),ctypes.byref(userParam))
        parse_error(error_code)

    def to_pwm(self,count:int)->pwm:
        """
        PWM模式时, 读取的CNT值实际是PWM的测量结果,需要提取出PWM值 
        Args: 	 CNT值,int类型
        Returns: PWM值,pwm类型
        Raises: None
        """
        count_value = ctypes.c_int(count)
        pwm_value=pwm_c()
        _libdaq2_cnt_to_pwm(ctypes.byref(count_value),ctypes.byref(pwm_value),1)

        return pwm(pwm_value.freq,pwm_value.duty)

class libdaq2_pwm(libdaq2_common):
    def __init__(self, device_name_sn:bytes, module_name:bytes):
        libdaq2_common.__init__(self,device_name_sn,module_name)
        self.__device_name_sn = device_name_sn
        self.__module_name = module_name

class DAQ7100(libdaq2_device):
    def __init__(self, device_sn:bytes|bytearray|str):
        if not isinstance(device_sn, (bytes,bytearray,str)):
            raise TypeError("device_sn type must be bytes|bytearray|str")
        elif isinstance(device_sn, (str)):
            _device_sn=device_sn.encode('utf-8') 
        else: 
            _device_sn=device_sn

        self.__device_sn = _device_sn
        libdaq2_device.__init__(self,_device_sn)

        self.DI=libdaq2_dio(self.__device_sn,b'DI')
        self.DO=libdaq2_dio(self.__device_sn,b'DO')
        self.DAC=libdaq2_dac(self.__device_sn,b'DAC')
        self.AUXADC=libdaq2_adc(self.__device_sn,b'AUXADC') # AUX ADC
        self.ADC=libdaq2_adc(self.__device_sn,b'ADC')# IEPE ADC
        self.PWM1=libdaq2_pwm(self.__device_sn,b'PWM1')
        self.PWM2=libdaq2_pwm(self.__device_sn,b'PWM2')
        self.CNT1=libdaq2_cnt(self.__device_sn,b'CNT1')
        self.CNT2=libdaq2_cnt(self.__device_sn,b'CNT2')
        pass

class DAQ7101(libdaq2_device):
    def __init__(self, device_sn:bytes|bytearray|str):
        if not isinstance(device_sn, (bytes,bytearray,str)):
            raise TypeError("device_sn type must be bytes|bytearray|str")
        elif isinstance(device_sn, (str)):
            _device_sn=device_sn.encode('utf-8') 
        else: 
            _device_sn=device_sn

        self.__device_sn = _device_sn
        libdaq2_device.__init__(self,_device_sn)

        self.ADC=libdaq2_adc(self.__device_sn,b'ADC')# IEPE ADC
        pass

class DAQ02XJKJ7102(libdaq2_device):
    def __init__(self, device_sn:bytes|bytearray|str):
        if not isinstance(device_sn, (bytes,bytearray,str)):
            raise TypeError("device_sn type must be bytes|bytearray|str")
        elif isinstance(device_sn, (str)):
            _device_sn=device_sn.encode('utf-8') 
        else: 
            _device_sn=device_sn

        self.__device_sn = _device_sn
        libdaq2_device.__init__(self,_device_sn)

        self.ADC=libdaq2_adc(self.__device_sn,b'ADC')# IEPE ADC
        self.DO=libdaq2_dio(self.__device_sn,b'DO')
        self.DAC1=libdaq2_dac(self.__device_sn,b'DAC1')	
        self.DAC2=libdaq2_dac(self.__device_sn,b'DAC2')				
        pass
		
class DAQ4210(libdaq2_device):
    def __init__(self, device_sn:bytes|bytearray|str):
        if not isinstance(device_sn, (bytes,bytearray,str)):
            raise TypeError("device_sn type must be bytes|bytearray|str")
        elif isinstance(device_sn, (str)):
            _device_sn=device_sn.encode('utf-8') 
        else: 
            _device_sn=device_sn

        self.__device_sn = _device_sn
        libdaq2_device.__init__(self,_device_sn)

        self.ADC=libdaq2_adc(self.__device_sn,b'ADC')
        self.DIO=libdaq2_dio(self.__device_sn,b'DIO')
        self.DAC=libdaq2_dac(self.__device_sn,b'DAC')
        self.PWM=libdaq2_pwm(self.__device_sn,b'PWM')
        self.CNT=libdaq2_cnt(self.__device_sn,b'CNT')
        pass

# 支持DAQ4211 DAQ4212型号
class DAQ4211(libdaq2_device):
    def __init__(self, device_sn:bytes|bytearray|str):
        if not isinstance(device_sn, (bytes,bytearray,str)):
            raise TypeError("device_sn type must be bytes|bytearray|str")
        elif isinstance(device_sn, (str)):
            _device_sn=device_sn.encode('utf-8') 
        else: 
            _device_sn=device_sn

        self.__device_sn = _device_sn
        libdaq2_device.__init__(self,_device_sn)

        self.ADC=libdaq2_adc(self.__device_sn,b'ADC')
        self.DIO=libdaq2_dio(self.__device_sn,b'DIO')
        self.DAC=libdaq2_dac(self.__device_sn,b'DAC')
        pass
# 支持DAQ4511
class DAQ4511(libdaq2_device):
    def __init__(self, device_sn:bytes|bytearray|str):
        if not isinstance(device_sn, (bytes,bytearray,str)):
            raise TypeError("device_sn type must be bytes|bytearray|str")
        elif isinstance(device_sn, (str)):
            _device_sn=device_sn.encode('utf-8') 
        else: 
            _device_sn=device_sn

        self.__device_sn = _device_sn
        libdaq2_device.__init__(self,_device_sn)

        self.ADC=libdaq2_adc(self.__device_sn,b'ADC')
        pass

class USB4012(libdaq2_device):
    def __init__(self, device_sn:bytes|bytearray|str):
        if not isinstance(device_sn, (bytes,bytearray,str)):
            raise TypeError("device_sn type must be bytes|bytearray|str")
        elif isinstance(device_sn, (str)):
            _device_sn=device_sn.encode('utf-8') 
        else: 
            _device_sn=device_sn

        self.__device_sn = _device_sn
        libdaq2_device.__init__(self,_device_sn)

        self.ADC=libdaq2_adc(self.__device_sn,b'ADC')
        self.DAC=libdaq2_dac(self.__device_sn,b'DAC')
        pass

# 支持DAQ-NET4312 DAQ-USB4312 DAQ-USB4313 DAQ-USB4314型号
class DAQ4312(libdaq2_device):
    def __init__(self, device_sn:bytes|bytearray|str):
        if not isinstance(device_sn, (bytes,bytearray,str)):
            raise TypeError("device_sn type must be bytes|bytearray|str")
        elif isinstance(device_sn, (str)):
            _device_sn=device_sn.encode('utf-8') 
        else: 
            _device_sn=device_sn

        self.__device_sn = _device_sn
        libdaq2_device.__init__(self,_device_sn)

        self.ADC=libdaq2_adc(self.__device_sn,b'ADC')
        self.DIO=libdaq2_dio(self.__device_sn,b'DIO')
        self.DAC=libdaq2_dac(self.__device_sn,b'DAC')
        pass

		
# 支持DAQ-NET4421 DAQ-USB4421 DAQ-USB4422 DAQ-USB4424型号
class DAQ4420(libdaq2_device):
    def __init__(self, device_sn:bytes|bytearray|str):
        if not isinstance(device_sn, (bytes,bytearray,str)):
            raise TypeError("device_sn type must be bytes|bytearray|str")
        elif isinstance(device_sn, (str)):
            _device_sn=device_sn.encode('utf-8') 
        else: 
            _device_sn=device_sn

        self.__device_sn = _device_sn
        libdaq2_device.__init__(self,_device_sn)

        self.ADC=libdaq2_adc(self.__device_sn,b'ADC')
        pass

# 支持DAQ-NET4340 DAQ-USB4340 DAQ-USB4341 DAQ-USB4342型号
class DAQ4340(libdaq2_device):
    def __init__(self, device_sn:bytes|bytearray|str):
        if not isinstance(device_sn, (bytes,bytearray,str)):
            raise TypeError("device_sn type must be bytes|bytearray|str")
        elif isinstance(device_sn, (str)):
            _device_sn=device_sn.encode('utf-8') 
        else: 
            _device_sn=device_sn

        self.__device_sn = _device_sn
        libdaq2_device.__init__(self,_device_sn)

        self.ADC=libdaq2_adc(self.__device_sn,b'ADC')
        pass
		
		
if __name__ == '__main__':
    print("Warning! you are running libdaq2 library file")
    libdaq2_init()
    version=libdaq2_get_version()
    print("dll verson:{}.{}.{},{}".format(version.major_ver,version.micro_ver,version.minor_ver,version.desc_str))
    device_count=libdaq2_device_get_count()
    if(device_count>0):
        print("detect {} device attached to PC".format(device_count))
        for index in range(0, device_count):
            device_sn   = libdaq2_device_get_sn(index)
            device = libdaq2_device(device_sn) #构造device 对象
            device.device_open()
            device_model=device.device_get_model()
            device_name=device.device_get_name()
            print("device index {} sn:{},name:{},model:{}".format(index,device_sn,device_name,device_model))
            dev_version=device.device_get_version()
            print("device bom:{},pcb:{},fw_ver:{},buildTime:{}".format(dev_version.bom_ver,dev_version.pcb_ver,dev_version.fw_ver_str,dev_version.fw_BuildTime))
    else:
        print("Warning! no device attached to PC")

    libdaq2_exit()
