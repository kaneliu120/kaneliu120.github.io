---
layout: default
title: 中文行业库
permalink: /zh/
---

<section class="hero">
  <p class="eyebrow">Chinese First</p>
  <h1>AI 人工替代中文行业库</h1>
  <p class="lede">基于“AI的人工替代全景分析”源文件夹整理。这里先发布中文版本，英文版本后续按同一结构扩展。</p>
  <p class="lede small">当前已发布 {{ site.zh_docs | size }} 篇中文行业研究页。</p>
</section>

<!-- catalog-zh:start -->
<section class="language-panel">
  <div class="language-copy">
    <p class="eyebrow">数据目录</p>
    <h2>公开网页数据目录：247 个数据来源</h2>
    <p>每个来源都有一页完整说明（英文为主，附中文简介）：输入参数、输出字段、样本预览、各渠道链接和价格。渠道包括 OpenData Shop 网店（200 个）、Apify（203 个）、MCP 服务器（240 个）、x402 按次付费（231 个）、Agensi（240 个）、RapidAPI（174 个）、API.market（108 个）和 APIHub.io（52 个），2026-12-12 核对。这些都是 OpenData Shop 的独立数据服务，与各数据来源网站没有隶属或背书关系。</p>
    <p><a href="/datasets/">打开数据目录</a> · <a href="/wiki/apify-actors/">Apify 目录</a> · <a href="/wiki/ai-gateway-apis/">MCP、x402 和 Agensi 目录</a> · <a href="/wiki/rapidapi-apis/">RapidAPI 目录</a></p>
  </div>
</section>
<!-- catalog-zh:end -->

<section class="language-panel">
  <div class="language-copy">
    <p class="eyebrow">Scope</p>
    <h2>排除已做 LinkedIn 终版的行业。</h2>
    <p>本页收录的是尚未进入 LinkedIn 终版流程的中文行业评估文档，直接按源文档发布，保留原始研究结构、表格和岗位评估内容。</p>
  </div>
</section>

<section class="post-list">
  {% assign docs_sorted = site.zh_docs | sort: "order_key" %}
  {% for doc in docs_sorted %}
  <article class="post-row">
    <div class="post-meta">{{ doc.source_code }}</div>
    <div class="post-copy">
      <h2><a href="{{ doc.url | relative_url }}">{{ doc.title }}</a></h2>
      {% if doc.source_file %}
      <p>{{ doc.source_file }}</p>
      {% endif %}
    </div>
  </article>
  {% endfor %}
</section>
