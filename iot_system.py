# iot_system.py
import time

class SmartBellSystem:
    def __init__(self):
        # 初始化门铃状态
        self.battery_enough = True  #电量
        self.app_logged_in = True   #app登录
        self.has_permission = True  #有权限
        self.firmware_version = "v1.0.0"    #版本
        self.is_online = True   #网络
        self.indicator_light = "OFF"  # 指示灯 （off未录制状态/BLINKING 指示灯闪烁录制状态）——有人时触发录制
        self.cloud_videos = []  # 模拟云端视频库
        self.app_notifications = []  #模拟APP收到的通知

    # --- 用例 01 测试接口 ---
    def motion_detection(self):
        """模拟有人经过门铃摄像头"""
        if not self.is_online:
            return "设备处于离线状态！"

        if self.battery_enough:
            self.indicator_light = "BLINKING"
            # 模拟云端保存15秒视频
            self.cloud_videos.append({"id": "vid_001", "duration": 15})
            # 模拟APP推送
            self.app_notifications.append({
                "title": "您的门铃检测有人经过",
                "target_url": "app://video/vid_001",
                "delay_seconds": 2  # 模拟2秒后收到
            })
            return "运行成功"
        return "电量不足，请及时充电！！"

    # --- 用例 02 相关的接口 ---
    def ota_test(self, power_cutoff=False):
        """模拟固件升级流程"""
        if not self.is_online:
            return "更新失败！原因：设备离线"

        # 开始升级到 v1.1.0
        if power_cutoff:
            # 模拟加载到50%时断电离线
            self.is_online = False
            return "登录中断"

        self.firmware_version = "v1.1.0"
        return "升级成功！"

    def power_on(self):
        """模拟设备上电恢复"""
        self.is_online = True
        self.indicator_light = "OFF"
        return "供电恢复成功"

    # --- 用例 03 相关的接口 ---
    def set_network_status(self, online_status: bool):
        """模拟网络开关控制"""
        self.is_online = online_status

    def press_bell(self):
        """模拟用户按压门铃"""
        if not self.is_online:
            # 断网期间按压，APP没有任何回应
            return "没有任何回复"

        self.app_notifications.append({
            "title": "有人正在按门铃",
            "delay_seconds": 1
        })
        return "门铃在响"