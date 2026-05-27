from audioop import add

import pytest
import yaml
from datetime import datetime
from sqlalchemy.sql.functions import now
from iot_system import SmartBellSystem
from models import Session, CaseResult


def load_cases():
    """读取 YAML 测试数据"""
    with open("bell_cases.yaml", "r", encoding="utf-8") as f:
        return yaml.safe_load(f)

cases=load_cases()
#定义fixture实现参数注入
@pytest.fixture
def bell():
    return SmartBellSystem()    #每次用例使用一个新的bell

@pytest.fixture
def db_session():
    session=Session()   #数据库session的fixture
    yield session
    session.close()

#                 1.读取yaml数据  2.初始化前置操作   3.执行测试步骤  4.断言测试结果
#--------------------------------------------------------------------------------------------
#sec_bell_01
def test_bell_01(bell,db_session):
    #读取&初始化
    case=cases['bell_01']

    bell.battery_enough=case['setup'].get('battery_enough')
    bell.is_online=case['setup'].get('is_online')
    #初始化数据库对象
    db_result=CaseResult(
        case_id="bell_01",
        title=case.get('title'),
        run_time=datetime.now(),
    )

    try:
        result=bell.motion_detection()

        assert result=="运行成功"
        assert bell.indicator_light==case['expected'].get('indicator_light')
        # assert bell.cloud_videos['duration'] ==case['expected'].get('video_duration')
        # assert bell.app_notifications['title']==case['expected'].get('app_note_title')
        # 加上 [0]，代表取云端生成的第一个视频的 duration
        assert bell.cloud_videos[0]['duration'] == case['expected'].get('video_duration')
        assert bell.app_notifications[0]['title'] == case['expected'].get('app_note_title')

        assert bell.app_notifications[-1]['delay_seconds']<=3

        db_result.is_passed=True
    except Exception as e:
        #如果断言失败就捕获异常，记录错误信息
        db_result.is_passed=False
        db_result.error_message=str(e)
        raise e
    finally:
        # #无论成功还是失败，都将结果写进数据库
        # db_session.add(db_result)
        # db_session.commit()
        print("\n=== 准备向数据库提交数据 ===")
        print(f"用例ID: {db_result.case_id}, 是否通过: {db_result.is_passed}")
        db_session.add(db_result)
        db_session.commit()
        print("=== 数据库提交完成 ===")

def test_bell_02(bell,db_session):
    case=cases['bell_02']
    bell.is_online=case['setup'].get('is_online')
    old_version=case['setup'].get('firmware_version')

    db_result=CaseResult(
        case_id="bell_02",
        title=case.get('title'),
        run_time=datetime.now(),
        actual_version=bell.firmware_version
    )

    try:
        #断电
        res_ota=bell.ota_test(power_cutoff=True)
        assert res_ota=="登录中断"
        assert bell.is_online is False

        #恢复用电
        res_onpower=bell.power_on()
        assert res_onpower=="供电恢复成功"
        assert bell.is_online is True

        #结果
        assert bell.firmware_version==old_version
        assert bell.is_online==case['expected'].get('is_online')

        db_result.is_passed=True
    except Exception as e:
       # 如果断言失败就捕获异常，记录错误信息
       db_result.is_passed = False
       db_result.error_message = str(e)
       raise e
    finally:
       # # 无论成功还是失败，都将结果写进数据库
       # db_session.add(db_result)
       # db_session.commit()
       print("\n=== 准备向数据库提交数据 ===")
       print(f"用例ID: {db_result.case_id}, 是否通过: {db_result.is_passed}")
       db_session.add(db_result)
       db_session.commit()
       print("=== 数据库提交完成 ===")


def test_bell_03(bell,db_session):
    case=cases['bell_03']
    bell.is_online=case['setup'].get('is_online')

    db_result=CaseResult(
        case_id="bell_03",
        title=case.get('title'),
        run_time=datetime.now(),
    )

    try:
        #关掉信号
        bell.set_network_status(False)

        #按压门铃
        res_presb=bell.press_bell()
        assert res_presb=="没有任何回复"

        #恢复信号
        bell.set_network_status(True)
        assert bell.is_online==case['expected'].get('is_online')
        res_presb=bell.press_bell()
        assert res_presb=="门铃在响"
        assert bell.app_notifications[-1]['title']=="有人正在按门铃"
        db_result.is_passed=True
    except Exception as e:
        db_result.is_passed = False
        db_result.error_message = str(e)
        raise e
    finally:
        # db_session.add(db_result)
        # db_session.commit()
        print("\n=== 准备向数据库提交数据 ===")
        print(f"用例ID: {db_result.case_id}, 是否通过: {db_result.is_passed}")
        db_session.add(db_result)
        db_session.commit()
        print("=== 数据库提交完成 ===")
