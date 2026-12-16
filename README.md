# Theoretical Industrial Organization Seminar (TIOS) Website

数据与代码彻底分离的学术研讨会官网模板，采用深海蓝 + 暖金学术排版风格，零外部 CDN/字体依赖，专为国内顺畅访问、多人协作与长期交接设计。

## 目录结构

```text
tios-seminar-website/
├── data/
│   ├── site.yml            # 网站基础信息（中英简介、邮箱、公众号/B站/小红书）
│   ├── seminars.yml        # ★ 日常维护唯一需要改的文件：近期预告与往期归档
│   └── organizers.yml      # 组织团队名单
├── templates/index.html    # 页面骨架（含微信分享 OpenGraph 标签）
├── assets/                 # 学术风样式与双语交互脚本（零外部依赖，国内秒开）
├── scripts/build.py        # YAML 语法校验与静态构建脚本
├── .github/
│   ├── workflows/deploy.yml       # 自动构建并发布到 GitHub Pages
│   └── ISSUE_TEMPLATE/            # 表单式“新增一期汇报”Issue 模板
├── CONTRIBUTING.md         # 给同学看的 3 分钟维护手册
└── CNAME.example           # 自定义域名配置示例
```

## 首次上线步骤

1. 在 `tios-seminar` 组织下新建公开仓库 `tios-seminar.github.io`。
2. 上传本仓库内所有文件（确保包含隐藏目录 `.github`）到 `main` 分支。
3. 进入仓库 `Settings → Pages → Source`，选择 **GitHub Actions**。
4. 进入 `Actions → Build and Deploy TIOS Website`，点击 **Run workflow** 完成首次发布。
5. 访问 `https://tios-seminar.github.io`。
