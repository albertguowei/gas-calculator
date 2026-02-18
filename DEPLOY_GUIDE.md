# 部署指南

## 当前状态
- Git 仓库已初始化
- 代码已提交到本地
- 需要完成 GitHub 认证后推送

## 步骤 1：GitHub 认证

打开命令行（按 Win+R，输入 cmd，回车），执行：

```
"C:\Program Files\GitHub CLI\gh.exe" auth login
```

按提示操作：
1. 选择 `GitHub.com`
2. 选择 `HTTPS`
3. 选择 `Login with a web browser`
4. 复制显示的验证码（如 `1234-5678`）
5. 按 Enter 打开浏览器
6. 在浏览器中粘贴验证码并授权

## 步骤 2：创建仓库并推送

认证成功后，执行：

```
cd C:\Users\alber\Desktop\hydrogen-calculator
"C:\Program Files\GitHub CLI\gh.exe" repo create gas-calculator --public --source=. --push
```

## 步骤 3：部署到 Streamlit Cloud

1. 打开 https://share.streamlit.io/
2. 用 GitHub 登录
3. 点击 "New app"
4. 选择 `albertguowei/gas-calculator`
5. Main file path: `app.py`
6. 点击 "Deploy!"

完成后你将获得一个类似 `https://gas-calculator-xxx.streamlit.app` 的公开网址。
