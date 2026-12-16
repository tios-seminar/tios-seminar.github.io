# TIOS 网站日常维护与协作手册

日常更新无需懂 HTML/CSS，也无需在本地配环境，直接在 GitHub 网页端即可完成。

## 一、新增一期 Seminar（3 分钟）

1. 打开 `data/seminars.yml`，点击右上角铅笔图标（Edit this file）。
2. 复制文件顶部的一个汇报条目，粘贴到 `seminars:` 下方最前面，填写 `id`、`date`、`speaker`、`affiliation`、`title`、`discussant`、`meeting_id` 等字段，保持 `status: "upcoming"`。
3. 点击右上角 **Commit changes** 提交。约 1 分钟后网页自动更新。

> 不会改 YAML 的老师或同学，也可以直接在仓库顶部点击 **Issues → New issue → 新增一期 TIOS 汇报** 填表，由维护同学复制到 `data/seminars.yml`。

## 二、会后归档

1. 打开 `data/seminars.yml`，找到刚结束的那一期。
2. 将 `status: "upcoming"` 改为 `status: "past"`，并补充 `slides_url` 和 `bilibili_url`。
3. 提交保存后，该期会自动归入 **Past Seminars** 对应年份下。

## 三、单期发布 SOP

- **会前 5–7 天**：更新 `data/seminars.yml` → 同步发公众号推文、微信群通知与小红书预告（文末统一附官网链接）。
- **会前 1 天**：群内二次提醒腾讯会议号，并向主讲人确认是否授权录屏上传 B 站。
- **会后 3 天内**：B 站上线回放 → 官网改为 `past` 并回填回放链接。
