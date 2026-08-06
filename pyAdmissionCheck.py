from email.mime.multipart import MIMEMultipart
from playwright.sync_api import sync_playwright
import time
import tkinter as tk
from tkinter import messagebox
import json
import os
import sys
import threading  # 新增多线程模块

import smtplib
from email.mime.text import MIMEText
from email.header import Header  # 关键：中文编码头


def send_email(subject, content):
    # 邮件正文
    msg = MIMEText(content, "plain", "utf-8")

    # ========== 修复核心：Header编码处理中文发件人 ==========
    # 格式：Header(昵称, 'utf-8').encode() + 邮箱
    msg["From"] = f"{Header('pyAdmissionCheck', 'utf-8').encode()} <{sender_email}>"
    msg["To"] = recv_email
    msg["Subject"] = Header(subject, "utf-8").encode()
    # ======================================================

    try:
        server = smtplib.SMTP_SSL(smtp_server, smtp_port)
        server.login(sender_email, auth_code)
        # 第一个参数必须和From里的邮箱一模一样
        server.sendmail(sender_email, recv_email, msg.as_string())
        print("发送成功！")
    except Exception as e:
        print("错误：", e)
    finally:
        server.quit()

# ===================== 路径兼容：源码 / exe打包通用 =====================
# 只保留后四个字符，其他替换成*
def mask_string(s: str) -> str:
    if len(s) <= 4:
        return s
    return "*" * (len(s) - 4) + s[-4:]


def get_app_root():
    """自动获取程序根目录（py源码 / exe打包通用）"""
    if getattr(sys, 'frozen', False):
        # 打包成exe运行
        return os.path.dirname(os.path.abspath(sys.executable))
    else:
        # 直接py文件运行
        return os.path.dirname(os.path.abspath(__file__))

def on_exit():
    # 异常提示弹窗无需线程，程序直接退出
    root = tk.Tk()
    root.withdraw()
    if mail:
        send_email("程序崩溃", "在手动排障前，你将不会通过此程序收到更新通知！")
    messagebox.showinfo("错误", "程序异常，请检查配置文件或网络！")
    messagebox.showinfo("错误", "若确认无误，请手动访问该查询网站，有任何验证手段，则该程序失效！")
    messagebox.showinfo("错误", "请手动重启该程序")
    root.destroy()
    exit()

MIN = 6
def load_config():
    app_dir = get_app_root()
    config_path = os.path.join(app_dir, "config.json")

    if not os.path.exists(config_path):
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror("配置缺失", f"未找到配置文件 config.json\n请将config.json放在exe同一文件夹！\n路径：{config_path}")
        root.destroy()
        exit(1)

    try:
        with open(config_path, "r", encoding="utf-8") as f:
            config = json.load(f)
        need_keys = ["TARGET_URL", "INPUT_CONTENT", "LOOP_INTERVAL", "HEADLESS", "WAIT_AFTER_CLICK", "MAIL", "SENDER", "AUTHORIZATION_CODE", "RECEIVER", "SMTP_SERVER", "SMTP_PORT", "MSG_BOX"]
        for key in need_keys:
            if key not in config:
                raise Exception(f"配置文件缺少字段：{key}")
        # 初始化last_status字段（首次运行不存在时创建）
        if "last_status" not in config:
            config["last_status"] = ""
        if "last_status_update_time" not in config:
            config["last_status_update_time"] = ""
        return config, config_path
    except json.JSONDecodeError:
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror("配置错误", "config.json 格式错误，检查引号、逗号语法！")
        root.destroy()
        exit(1)
    except Exception as e:
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror("配置读取失败", str(e))
        root.destroy()
        exit(1)

# 读取配置 + 获取配置文件路径
cfg, CONFIG_FILE_PATH = load_config()
TARGET_URL = "https://gjzwfw.www.gov.cn/col/col1388/index.html"
INPUT_CONTENT = cfg["INPUT_CONTENT"]
MASK_INPUT_CONTENT = mask_string(cfg["INPUT_CONTENT"])
LOOP_INTERVAL = cfg["LOOP_INTERVAL"]
HEADLESS = cfg["HEADLESS"]
WAIT_AFTER_CLICK = cfg["WAIT_AFTER_CLICK"]
# 读取上次保存的状态
LAST_SAVED_STATUS = cfg.get("last_status", "")

msg_box = cfg["MSG_BOX"]
mail = cfg["MAIL"]
sender_email = cfg["SENDER"]
auth_code = cfg["AUTHORIZATION_CODE"]
recv_email = cfg["RECEIVER"]

smtp_server = cfg["SMTP_SERVER"]
smtp_port = cfg["SMTP_PORT"]



def save_status_to_config(status_text: str):
    """弹窗关闭后，把最新状态写入config.json的last_status"""
    try:
        # 先重新读取最新配置（防止并发修改）
        with open(CONFIG_FILE_PATH, "r", encoding="utf-8") as f:
            temp_cfg = json.load(f)
        # 更新状态，同时记录更新时间
        temp_cfg["last_status"] = status_text
        temp_cfg["last_status_update_time"] = time.strftime("%Y-%m-%d %H:%M:%S")
        # 写回文件，格式化输出方便阅读
        with open(CONFIG_FILE_PATH, "w", encoding="utf-8") as f:
            json.dump(temp_cfg, f, ensure_ascii=False, indent=4)
        print(f"状态已写入config.json -> {status_text}")
        # 同步更新内存内全局上次状态
        global LAST_SAVED_STATUS
        LAST_SAVED_STATUS = status_text
    except Exception as e:
        print(f"写入状态到配置文件失败: {str(e)}")


def _alert_thread_task(status_text: str):
    """子线程内部执行弹窗逻辑，独立窗口不阻塞主循环"""
    root = tk.Tk()
    root.withdraw()
    root.attributes("-topmost", True)
    messagebox.showinfo("录取状态更新", status_text)
    root.destroy()

def show_alert(status_text: str):
    """新开独立守护线程弹出置顶弹窗，不阻塞查询循环"""
    alert_thread = threading.Thread(
        target=_alert_thread_task,
        args=(status_text,),
        daemon=True  # 主程序退出自动销毁弹窗线程
    )
    alert_thread.start()
    print(f"弹窗线程已启动，不阻塞查询循环")


if LOOP_INTERVAL < MIN * 10:
    messagebox.showinfo("警告",
                        "你的访问过于频繁，为保证网站正常运行，请在将查询间隔设置在60s以上！")
    exit()

def auto_query():
    global LAST_SAVED_STATUS
    with sync_playwright() as p:
        browser = p.chromium.launch(
            channel="msedge",
            headless=HEADLESS,
            args=[
                "--no-sandbox",
                "--disable-gpu",
                "--disable-dev-shm-usage",
                "--mute-audio"
            ]
        )
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 Edg/120.0.0.0"
        )
        page = context.new_page()

        print(f"【启动】目标地址：{TARGET_URL}，每{LOOP_INTERVAL}秒查询一次")
        print(f"当前查询考号：\033[33m{MASK_INPUT_CONTENT}\033[0m")
        print(f"程序目录：{get_app_root()}")
        print(f"上次保存状态：{LAST_SAVED_STATUS}")
        print("Ctrl + C 停止程序\n")
        print("如果认为有用，就在GitHub/Gitee上给个Star吧~")
        print("<Github> https://github.com/PSMCX/pyAdmissionCheck")
        print("<Gitee> https://gitee.com/Personal_Maker/pyAdmissionCheck")
        page.goto(TARGET_URL, timeout=30000)

        try:
            while True:
                current_time = time.strftime("%Y-%m-%d %H:%M:%S")
                target_status = None
                try:
                    page.locator("#hm").fill(INPUT_CONTENT)
                    page.locator('button[onclick="test()"]').click()
                    page.wait_for_timeout(WAIT_AFTER_CLICK)

                    alert_btn = page.locator("#okAlert")
                    if alert_btn.is_visible(timeout=500):
                        alert_btn.click()
                        page.wait_for_timeout(800)

                    result_text = page.locator("body").text_content().strip()
                    all_lines = [line.strip() for line in result_text.splitlines() if line.strip()]

                    for idx, line in enumerate(all_lines):
                        if "当前状态" in line:
                            if idx + 1 < len(all_lines):
                                if "温馨提示" not in all_lines[idx + 1]:
                                    target_status = all_lines[idx + 1]
                                else:
                                    target_status = "暂无物流，请耐心等待"
                            break

                    print(f"========== [{current_time}] 查询结果 ==========")
                    if target_status:
                        print(f"当前抓取状态：{target_status}")
                        # print(f"配置内上次状态：{LAST_SAVED_STATUS}")
                        # ==================== 核心判断逻辑 ====================
                        if target_status != LAST_SAVED_STATUS:
                            # 内容更新：邮件、保存、弹窗（线程不阻塞）
                            print(f"[{current_time}] \033[32m录取通知书邮件状态更新\033[0m")
                            if mail:
                                send_email("录取通知书邮件状态更新", target_status)
                            save_status_to_config(target_status)
                            if msg_box:
                                show_alert(target_status)
                        else:
                            print(f"[{current_time}] 暂无新消息")
                    else:
                        print("未找到【当前状态】对应内容，跳过处理")
                    print("="*51 + "\n")

                except Exception as err:
                    print(f"[{current_time}] 查询失败：{str(err)}\n")
                    on_exit()

                time.sleep(LOOP_INTERVAL)

        except KeyboardInterrupt:
            print("\n【停止】收到终止指令，关闭浏览器")
        finally:
            browser.close()
            print("程序已正常退出")


if __name__ == "__main__":
    print("作者：bilibili@Personal_Maker vs DouBao")
    print("当前程序版本: v1.3 可能是最终版本")
    print("该项目不考虑长期维护！config内容无加密，请谨慎分享config文件！！！！")
    print("若产生不良后果，责任自负，作者概不负责")
    print("使用前请检查准考证号或邮件编号是否正确填写（即将在下方黄字呈现），不保留中括号，不要多敲空格！具体要求见帮助文档范例")
    print("使用前请检查网络是否通畅，报错不一定有弹窗提示，若程序闪退且无其他问题，请尝试重启程序")
    time.sleep(0.5)
    auto_query()