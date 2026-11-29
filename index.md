---
layout: default
title: AI Industry Replacement Analysis
---

<section class="hero">
  <p class="eyebrow">GitHub Pages</p>
  <h1>AI Industry Replacement Analysis</h1>
  <p class="lede">Long-form articles from Kane's LinkedIn industry series, plus a catalog of the public web data products he builds.</p>
  <div class="action-row">
    <a class="button-link" href="{{ '/en/' | relative_url }}">English Industry Library</a>
    <a class="button-link" href="{{ '/zh/' | relative_url }}">中文行业库</a>
    <a class="button-link" href="{{ '/datasets/' | relative_url }}">Data catalog</a>
    <a class="button-link" href="{{ '/datasets/' | relative_url }}">Data catalog</a>
    <a class="button-link" href="{{ '/profile/' | relative_url }}">GitHub README</a>
    <a class="button-link secondary" href="https://github.com/kaneliu120">GitHub Profile</a>
  </div>
</section>

<section class="profile-intro">
  <div class="profile-copy">
    <p class="eyebrow">What I build</p>
    <h2>OpenData Best: public web data from 127 sources, as datasets, Actors, MCP tools and APIs.</h2>
    <div class="actor-callout">
      <p><strong><a href="{{ '/datasets/' | relative_url }}">Public web data catalog</a></strong> — every source with what one row contains, sample fields, inputs, and links to each channel.</p>
      <p><a href="https://shop.opendata.best/">OpenData Shop</a> — 124 ready-to-order CSV and Excel datasets, each with a free sample CSV.</p>
      <p><a href="https://apify.com/lentic_clockss">128 Apify Actors</a> — billed per delivered row; run them from Apify Console, the API, n8n, Make or Clay.</p>
      <p>For AI agents: the <a href="https://ai.opendata.best/">MCP gateway</a> (114 sources) and the <a href="https://x402.opendata.best/">x402 gateway</a> (99 sources, paid per row in USDC). Also on <a href="https://api.market/store/opendata-best">API.market</a> (40) and RapidAPI (67).</p>
    </div>
    <p class="lede small">Also: <a href="https://opendata.best">opendata.best</a>, a unified API for government data.</p>
  </div>
  <div class="profile-badges">
    <a href="https://shop.opendata.best/"><img src="https://img.shields.io/badge/OpenData_Shop-124_datasets-1f6feb?style=flat-square" alt="OpenData Shop 124 datasets"></a>
    <a href="{{ '/datasets/' | relative_url }}"><img src="https://img.shields.io/badge/Catalog-127_sources-8b4a1f?style=flat-square" alt="Data catalog 127 sources"></a>
    <a href="https://apify.com/lentic_clockss"><img src="https://img.shields.io/badge/Apify_Store-128_Actors-2ea44f?style=flat-square" alt="Apify Store 128 Actors"></a>
    <a href="https://ai.opendata.best/"><img src="https://img.shields.io/badge/MCP-114_sources-6f42c1?style=flat-square" alt="MCP 114 sources"></a>
    <a href="https://x402.opendata.best/"><img src="https://img.shields.io/badge/x402_USDC-99_sources-0052ff?style=flat-square" alt="x402 99 sources"></a>
    <a href="https://www.linkedin.com/in/boliu2024/"><img src="https://img.shields.io/badge/LinkedIn-Bo_Liu-0A66C2?style=flat-square&logo=linkedin" alt="LinkedIn Bo Liu"></a>
  </div>
</section>

<section class="language-panel">
  <div class="language-copy">
    <p class="eyebrow">Publishing Structure</p>
    <h2>Two-language publishing path.</h2>
    <p>English long-form articles stay in the main archive. The Chinese-first industry library lives under <a href="{{ '/zh/' | relative_url }}">/zh/</a>. The English counterpart library lives under <a href="{{ '/en/' | relative_url }}">/en/</a> and is being rebuilt from the same source analysis folder.</p>
  </div>
</section>

<section class="post-list">
  {% assign posts_sorted = site.posts | sort: "date" | reverse %}
  {% for post in posts_sorted %}
  <article class="post-row">
    <div class="post-meta">{{ post.date | date: "%B %-d, %Y" }}</div>
    <div class="post-copy">
      <h2><a href="{{ post.url | relative_url }}">{{ post.title }}</a></h2>
      {% if post.subtitle %}
      <p>{{ post.subtitle }}</p>
      {% endif %}
    </div>
  </article>
  {% endfor %}
</section>
