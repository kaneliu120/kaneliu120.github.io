---
layout: page
title: "Data Collection Compliance"
permalink: /opendata-best-docs/compliance/
sitemap: false
---

> This page is no longer updated. The current rules are on [Acceptable use](https://shop.opendata.best/pages/acceptable-use), the [Privacy policy](https://shop.opendata.best/pages/privacy) and the [Terms of service](https://shop.opendata.best/pages/terms). Documentation: [shop.opendata.best/docs](https://shop.opendata.best/docs).
>
> 本页不再更新。现行规则见[可接受使用](https://shop.opendata.best/pages/acceptable-use?lang=zh)、[隐私政策](https://shop.opendata.best/pages/privacy?lang=zh)和[服务条款](https://shop.opendata.best/pages/terms?lang=zh)。

# Data Collection Compliance · 数据合规说明

**OpenData Best (OpenData Shop)** · Version 2.0 · 2026-11-29 · Contact: ops@opendata.best

[English](#english) · [中文](#中文)

---

## English

### Statement

OpenData Best returns structured rows from publicly accessible web pages: listings, directories and product catalogs
that anyone can view without logging in. The service never uses end-user login credentials. It does not collect
passwords, payment card data or private account data. Each delivered row keeps only the fields that the dataset needs.
Rights holders can request removal at **ops@opendata.best**.

### Scope of the service

- **What it covers.** Public web listings, directories and product catalogs: products and prices, local businesses,
  job postings, property listings, hotels and travel, events, and B2B supplier directories.
- **How customers receive data.** Through the Structured Public Web Data API: MCP at `https://ai.opendata.best/mcp`
  (OAuth 2.1 or an API key) and the keyless catalog at `https://ai.opendata.best/public/mcp`, plus ready-made files at
  [shop.opendata.best](https://shop.opendata.best). One row describes one entity.
- **What customers cannot supply.** Customers cannot give the service their own passwords, session cookies or account
  tokens for third-party websites, and the service does not ask for them.

### Data minimization and privacy

- Each dataset has a documented row schema. Rows are limited to the fields in that schema.
- Most datasets describe products, prices, companies and public postings. Where a public page shows contact details,
  datasets keep the business contact channel (for example a shop's public phone number), not personal contact details
  of private individuals, wherever the schema allows.
- The service does not collect passwords, payment card numbers, bank account numbers, government ID numbers or
  content from private accounts, private groups or private messages.
- API keys are stored by the service only as needed to authenticate requests. Keys can be revoked at any time on the
  [API keys page](https://shop.opendata.best/pages/account/ai).

### Customer responsibilities

Customers must use the data lawfully, including applicable data-protection law, and must not use it to identify,
profile or contact private individuals, or to send unsolicited messages. Full terms:
[Terms of service](https://shop.opendata.best/pages/terms) · [Privacy policy](https://shop.opendata.best/pages/privacy).

### Removal requests and contact

Rights holders, website operators and individuals can ask for data to be removed or excluded by writing to
**ops@opendata.best**. Please include the website, the page addresses or record identifiers, and the reason.
We acknowledge requests and remove confirmed records from future deliveries.

---

## 中文

### 声明

OpenData Best 提供公开可访问网页信息的结构化数据：任何人无需登录即可查看的公开列表、目录与商品目录。
服务不使用终端用户的登录凭据，不收集密码、支付卡信息或私密账户数据；每一行交付数据只保留该数据集所需的字段。
权利人可通过 **ops@opendata.best** 申请移除。

### 服务范围

- **覆盖内容：** 公开的商品与价格、本地商户、招聘岗位、房源、酒店与旅行、活动、B2B 供应商目录等。
- **交付方式：** 结构化公开网页数据 API：MCP 端点 `https://ai.opendata.best/mcp`（OAuth 2.1 或 API 密钥），
  免密钥目录端点 `https://ai.opendata.best/public/mcp`，以及 [shop.opendata.best](https://shop.opendata.best) 的现成数据文件。每行对应一个实体。
- **客户不能提供的内容：** 客户不能向服务提交其在第三方网站的密码、会话 Cookie 或账户令牌，服务也不会索取。

### 数据最小化与隐私

- 每个数据集都有公开的字段说明，交付行只包含说明中的字段。
- 多数数据集描述商品、价格、公司与公开发布的信息。公开页面上出现联系方式时，在字段允许的范围内只保留商户的对外联系渠道，不保留私人个人的联系方式。
- 不收集密码、支付卡号、银行账号、证件号码，以及私密账户、私密群组或私信中的内容。
- API 密钥仅用于验证请求，可随时在 [API 密钥页面](https://shop.opendata.best/pages/account/ai) 吊销。

### 客户责任

客户须合法使用数据（包括适用的数据保护法律），不得用于识别、画像或联系私人个人，也不得用于发送未经请求的信息。
完整条款见 [服务条款](https://shop.opendata.best/pages/terms) 与 [隐私政策](https://shop.opendata.best/pages/privacy)。

### 移除申请与联系方式

权利人、网站运营方及个人可发送邮件至 **ops@opendata.best** 申请移除或排除数据，请注明网站、页面地址或记录标识以及原因。
我们会确认收到申请，并在核实后从后续交付中移除相关记录。
