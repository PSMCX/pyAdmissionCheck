# 使用前务必修改```config.json```
# 录取状态自动查询监控工具

## 项目简介 

基于 Python + Playwright(Edge) 开发的定时页面自动查询工具，自动循环查询官方政务页面录取状态，状态更新时弹出置顶Windows弹窗提醒，支持源码直接运行、打包为独立exe程序，配置文件统一管理参数，无需修改代码即可切换查询信息、调整运行规则。

 ## 一、功能概述 

1. **定时自动循环查询**
后台自动打开Edge浏览器（支持无头无界面模式），按设定间隔自动填写查询编号、点击查询按钮，抓取页面录取状态文本。
2. **状态变更弹窗提醒**
对比本次抓取结果与上次保存状态，内容发生变化时弹出**置顶Windows提示框**，第一时间推送最新录取状态.
3. **状态持久化保存**  
 每次状态更新自动写入 `config.json`，同时记录更新时间，重启程序可读取上次查询记录，避免重复弹窗。 
4. **完善异常处理**  
- 缺失配置文件、JSON语法错误、配置字段不全自动弹窗提示并退出； 
- 查询网络/页面加载失败弹出统一错误提示；
- 访问间隔低于60秒强制拦截，防止高频访问网站风控；
- 页面无结果弹窗自动点击确认，持续循环查询。
5. **双运行模式兼容**   
原生py源码运行 / PyInstaller打包exe运行自动适配路径，`config.json` 统一放在程序同目录即可。
6. **浏览器优化配置** 
Edge内核、静音、无沙箱、禁用GPU，减少内存占用，无头模式静默后台运行，不干扰电脑操作。 
## 二、config.json 配置文件说明
### 1. 完整配置模板 
```json 
{
	"TARGET_URL": "https://gjzwfw.www.gov.cn/col/col1388/index.html",
    "INPUT_CONTENT": "26000000000000", 
	"LOOP_INTERVAL": 120,
    "HEADLESS": true,
    "WAIT_AFTER_CLICK": 1500,
    "last_status": "",
    "last_status_update_time": "",
    "MSG_BOX": true,
    "MAIL": false,
    "SENDER": "xxx@qq.com",
    "AUTHORIZATION_CODE": "NOT PASSWORD",
    "RECEIVER": "xxx@xxx.com",
    "SMTP_SERVER": "smtp.qq.com",
    "SMTP_PORT": 465
} 
```
### 2. 字段详细释义
| 配置项                       | 类型     | 说明                                                        | 约束要求                      |
|---------------------------|--------|-----------------------------------------------------------|---------------------------|
| `TARGET_URL`              | string | 该参数已弃用                                                    | 你改了也没用                    |
| `INPUT_CONTENT`           | string | 你的邮件号/准考证号，填纯数字，不保留中括号，如上例所示                              | 填写真实查询内容                  |
| `LOOP_INTERVAL`           | int    | 循环查询间隔，单位：秒                                               | **必须 ≥60**，小于60程序直接退出警告   |
| `HEADLESS`                | bool   | Edge无头模式开关<br>`true`：无浏览器窗口后台静默运行<br>`false`：弹出浏览器可视化窗口调试 | 推荐正式使用true                |
| `WAIT_AFTER_CLICK`        | int    | 点击查询按钮后页面等待加载时间，单位毫秒                                      | 建议1000~3000               |
| `last_status`             | string | 程序自动维护，记录上一次抓取到的录取状态，**无需手动修改**                           | 程序自动读写                    |
| `last_status_update_time` | string | 程序自动维护，上次状态更新时间戳，**无需手动修改**                               | 程序自动读写                    |
| `MSG_BOX`                 | bool   | 是否弹出提示窗口                                                  | 是：ture;否：false            |
| `MAIL`                    | bool   | 是否发送邮件（不会弄就填false）                                        | 是：ture;否：false            |
| `SENDER`                  | string | 发件人邮箱                                                     | 建议QQ邮箱，这样你只要改授权码就行        |
| `AUTHORIZATION_CODE`      | string | 授权码，不是密码！！！                                               | 自行搜索获取教程，实在不会就别开这个功能      |
| `RECEIVER`                | string | 收件人邮箱                                                     | 不能与发件人邮箱相同，邮箱种类自由         |
| `SMTP_SERVER` | string | 邮箱对应smtp服务器地址                                         | 这里提供了QQ邮箱的，是正确的，其他常见邮箱见下表 |
| `SMTP_PORT` | int    | 邮箱对应smtp服务器地址对应的SSL端口                                     | 这里提供了QQ邮箱的，是正确的，其他常见邮箱见下表 |

> 常用邮箱SMTP服务器地址及SSL端口表
> 
> | 邮箱服务商       | SMTP服务器地址          | SSL端口 |
> | ---------------- | ----------------------- | ------- |
> | QQ邮箱           | smtp.qq.com             | 465     |
> | 163网易邮箱      | smtp.163.com            | 465     |
> | 126邮箱          | smtp.126.com            | 465     |
> | Gmail谷歌邮箱    | smtp.gmail.com          | 465     |
> | Outlook/Hotmail  | smtp.office365.com      | 465     |
> | 新浪邮箱(sina)   | smtp.sina.com           | 465     |
> | 搜狐邮箱(sohu)   | smtp.sohu.com           | 465     |
> | 139移动邮箱      | smtp.139.com            | 465     |
> | 189电信邮箱      | smtp.189.cn             | 465     |
> | 阿里云企业邮箱   | smtp.mxhichina.com      | 465     |
> | 腾讯企业邮箱     | smtp.exmail.qq.com      | 465     |

### 3. 配置文件注意事项 
1. 文件必须命名为 `config.json`，和脚本/exe放在**同一文件夹**；
2. JSON语法严格，键名双引号、逗号不能多余，中文无需转义；
3. `last_status` 相关字段由程序自动读写，手动修改会导致重复弹窗；
4. 不要分享你的 `config.json`，内置个人查询编号，存在隐私泄露风险。
## 三、使用方法 
### 环境要求
- Python 3.8 及以上 Windows 系统
- 本地已安装 Microsoft Edge（程序依赖Edge内核）
### 方式1：源码直接运行（开发/调试）
1. 安装依赖库
```bash 
# 安装核心依赖
pip install playwright
# 安装Edge浏览器驱动（chromium内核）
python -m playwright install msedge 
```
2. 在脚本同目录打开 `config.json`，填入你的查询信息；

   > 可以使用记事本（Notepad）等文本编辑工具打开并修改

3. 启动程序 ```bash python main.py ``` 

4. 停止程序：控制台按下 `Ctrl + C` 正常关闭浏览器退出。
### 方式2：打包exe运行（无Python环境，普通用户）
1. 先完成上述依赖安装，执行打包命令（见下方「项目构建」）；
2. 打包完成后，进入 `dist` 文件夹，取出生成的exe程序；
3. 在exe同目录放置 `config.json` 配置文件；
4. 双击exe直接启动，黑框控制台输出查询日志，最小化后台挂机即可。
### 运行规则说明
1. 程序启动校验查询间隔，低于60秒弹窗警告并强制退出；
2. 每次循环打印当前时间、查询编号、上次保存状态；
3. 页面出现无结果弹窗会自动点击确认，持续循环；
4. 抓取到「当前状态」更新时，弹出置顶提示框，同时写入配置文件；
5. 页面加载/网络异常直接弹出错误提示，程序终止，需手动重启。 
## 四、项目构建（打包为exe可执行文件）
### 1. 安装打包工具
```bash
pip install pyinstaller
```
### 2. 打包命令
```bash
# Windows PowerShell / CMD 执行
pyinstaller -F --add-data "config.json;." --collect-binaries playwright .\pyAdmissionCheck.py
```
### 3. 打包输出目录 执行打包后自动生成3个目录/文件：
- `dist/`：打包完成的exe程序（取用此文件）；
- `build/`：打包临时缓存文件，可删除；
- `main.spec`：打包配置脚本，一般无需修改。
### 4. 打包后部署步骤
1. 将 `dist/main.exe` 复制到新文件夹；
2. 新建 `config.json` 配置文件，填写个人查询信息，与exe同级；
3. 直接双击exe运行，无需安装Python、Playwright。
