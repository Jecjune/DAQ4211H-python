# 准备资源

1. 根据使用的平台解压libdaq2中的压缩包
3. 加载设备规则使设备可以直接被普通用户使用
将linux-x86_64/ZishuTech_daq.rules 中的rules写入/etc/udev/rules.d/中
然后重载规则：
sudo udevadm control --reload-rules
sudo udevadm trigger

# 硬件连接注意事项
- 如果需要跑满速率，必须使用网线连接。
- **注意，必须先给采集卡上电后再连接设备，以防采集卡还未开始工作而被输入端高压击穿**

# 校准以及运行
需要先准备一个`adc_config.yaml`以提供配置。
```shell
cp adc_config_default.yaml adc_config.yaml
```

然后需要进行校准，把所有输入通道接到地上，然后运行校准脚本：
```shell
python3 adc_calibrate.py
```
根据`adc_config_default.yaml`中的注释修改配置，然后开始采集数据.
仅终端显示：
```shell
python example_daq4211h_yaml.py
```
使用plotjuggle:
```shell
python example_daq4211h_yaml.py --plotjuggle-ip 172.18.25.192 --plotjuggle
```

如果需要写入csv，请在`adc_config_default.yaml`中填写`data_save_path`.