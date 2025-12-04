# Git/GitHub 配置说明

## 🔐 安全登录方式

### 方法一：使用个人访问令牌（推荐）
1. 登录GitHub网站
2. 进入 Settings → Developer settings → Personal access tokens
3. 生成新的token，选择所需权限
4. 使用token代替密码进行Git操作

### 方法二：SSH密钥（最安全）
```bash
# 生成SSH密钥
ssh-keygen -t rsa -b 4096 -C "todayok@sohu.com"

# 添加到GitHub账户
# 复制 ~/.ssh/id_rsa.pub 的内容到GitHub SSH设置
```

### 方法三：Git凭据管理器
已配置：`git config --global credential.helper manager`
首次push时会弹出登录窗口，输入一次后会自动保存。

## ⚠️ 重要提醒
- **不要**在代码中明文存储密码
- **不要**将密码提交到版本控制
- 定期更换GitHub密码和访问令牌

## 🚀 推荐配置
```bash
git config --global user.email "todayok@sohu.com"
git config --global user.name "Your Name"  # 替换为您的用户名
```

---
*创建时间: 2025年12月4日*