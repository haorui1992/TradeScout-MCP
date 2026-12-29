# TradeScout-MCP

**An open-source AI lead research & scoring backend for B2B exporters — works as a CLI, n8n/Make.com node, and MCP Server for AI Agents.**

> 专为外贸 B2B 打造的开源 AI 买家背调与评分底座：抓官网、搜索兜底、结构化提取、1–10 分评级、生成合规开发信草稿。既能命令行批量跑，也能让 Claude / Cursor / Gemini 直接调用。

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)
[![MCP Ready](https://img.shields.io/badge/MCP-Ready-purple.svg)](https://modelcontextprotocol.io/)
⭐ **If this saves you hours of manual lead research, star this repo — it helps more exporters find it.**

---

## Why this exists / 为什么做这个

Most B2B exporters still research overseas buyers by hand: open website → guess if they are a factory or trader → copy emails → write cold emails from scratch. TradeScout turns that into one reproducible, AI-callable step.

大多数外贸人背调客户靠手动：开官网、判断工厂还是贸易商、抄邮箱、憋开发信。TradeScout 把这一整套变成一条可复用的命令，也变成 AI Agent 的一个工具。

**Anti-hallucination by design / 防幻觉设计**
- Only analyzes public website text + public search snippets — no invented company facts.
- Every returned email / phone / LinkedIn URL is **verified against the fetched context**; anything not literally present is dropped.
- `match_score` (1–10) and `lead_tier` are always consistent; no evidence → score 1.
- Cold email drafts avoid superlatives and leave `[Your Name]` for you to sign.

---

## Quick Start (3 steps) / 三步启动

```bash
# 1. Clone & install
git clone https://github.com/<your-username>/TradeScout-MCP.git
cd TradeScout-MCP
pip install -r requirements.txt

# 2. Set a free Gemini API key (https://aistudio.google.com/apikey)
export GEMINI_API_KEY="your_key_here"     # Windows PowerShell: $env:GEMINI_API_KEY="your_key_here"

# 3. Run a single lead, or batch a CSV
python scout.py --company "Nordic Poly Recycling AB" --website example-nordic-recycling.com --country Sweden --industry "plastic recycling machinery"
python scout.py --input sample_input.csv --output researched_leads.csv
```

Optional: `--format json` for n8n / Make.com / scripts, `--raw-text "..."` to analyze text you already have, `--delay 2` to slow down batches, `--model gemini-2.5-flash` to change model.

### Prefer another model? / 换用其他模型

Set `SCOUT_PROVIDER=openai-compatible` to use any OpenAI-compatible endpoint — Agnes AI (free tier), OpenRouter, DeepSeek, OpenAI, or a local Ollama server:

```bash
export SCOUT_PROVIDER=openai-compatible
export OPENAI_API_KEY="your_key_here"
export OPENAI_BASE_URL="https://apihub.agnes-ai.com/v1"   # example: Agnes AI
export OPENAI_MODEL="agnes-3.0-flash"                     # example: free tier
python scout.py --company "Nordic Poly Recycling AB" --website example-nordic-recycling.com --country Sweden
```

Windows PowerShell: `$env:SCOUT_PROVIDER="openai-compatible"` etc. See `.env.example` for all variables.

### Output schema / 输出字段示例

```json
{
  "company_name": "Example Plastics GmbH",
  "website": "https://example.com",
  "country": "Germany",
  "industry_focus": "plastic recycling machinery",
  "sources": "website, search_fallback",
  "model": "gemini-2.5-flash",
  "business_type": "End Factory / Manufacturer",
  "main_products": "Post-industrial PP/PE film recycling and pelletizing",
  "match_score": 9,
  "lead_tier": "A-High Priority",
  "contact_info": "info@example.com; +49 123 456789",
  "outreach_draft_en": "Hi [Company Name] team, ... [Your Name]"
}
```

### Real-world sample, anonymized / 真实背调样本（已脱敏）

Nine public companies were run through `scout.py` with `industry_focus = "plastic recycling machinery"`. Company names, websites and product model names are anonymized; **no contact info was invented** — every row returned `Not specified` because no public email/phone/LinkedIn appeared in the fetched homepage text. Full CSV: [`sample_research_results.csv`](sample_research_results.csv).

| Lead ID | Country | Business Type | Score | Tier | Main Products (Anonymized) |
| --- | --- | --- | :---: | --- | --- |
| Example A1 | Germany | End Factory / Manufacturer | 9 | A-High Priority | Shredders, recycling plants, conveying & separation systems for plastics, RDF and biomass |
| Example A2 | Austria | End Factory / Manufacturer | 10 | A-High Priority | Plastic recycling machinery and systems for rPET and polyolefin processing |
| Example A3 | Austria | End Factory / Manufacturer | 9 | A-High Priority | Machinery for woven plastic sacks, PET recycling and compounding |
| Example A4 | Germany | End Factory / Manufacturer | 10 | A-High Priority | Complete plastic recycling plants: shredders, granulators, washing, separation and drying lines |
| Example B1 | India | Trader / Importer | 6 | B-Medium | B2B portal and sourcing platform for plastics machinery and recycled polymers |
| Example B2 | France | Trader / Importer | 6 | B-Medium | Online marketplace for used industrial equipment incl. plastic & rubber machinery |
| Example C1 | Austria | End Factory / Manufacturer | 4 | C-Low / Skip | Extrusion lines for plastic film, sheet, coating and laminating |
| Example C2 | Sweden | Irrelevant / Unclear | 1 | C-Low / Skip | Furniture and home accessories |
| Example C3 | United States | Irrelevant / Unclear | 1 | C-Low / Skip | Coffee beverages, food and retail merchandise |

Sample generated cold email draft (from Example A1, anonymized):

> Subject: Optimizing your plastic recycling lines
>
> Hi [Name], I came across your company and saw your focus on shredding and recycling systems for plastics. We specialize in [specific related technology] that complements your existing shredding and separation lines. Would a short call next week be useful to explore how we can support your projects?
>
> Best regards, [Your Name]

---

## Connect to AI Agents (MCP) / 接入 AI 智能体

This is the core interface: once wired, Claude / Cursor / Gemini can call `analyze_b2b_buyer` directly inside a conversation.

```bash
export GEMINI_API_KEY="your_key_here"
python mcp_server.py
```

**Claude Desktop / Cursor (`mcp.json`)**

```json
{
  "mcpServers": {
    "tradescout": {
      "command": "python",
      "args": ["D:/path/to/TradeScout-MCP/mcp_server.py"],
      "env": { "GEMINI_API_KEY": "your_key_here" }
    }
  }
}
```

Available tools:
| Tool | Use case |
| --- | --- |
| `analyze_b2b_buyer` | Give company name + website + country → full report |
| `analyze_b2b_buyer_from_text` | Give public text you already collected → full report without fetching |

**n8n / Make.com**: run `python scout.py --input leads.csv --output researched.json --format json` in an Execute Command / Run Script node, then map `lead_tier` and `contact_info` into Airtable or Google Sheets.

---

## What's inside / 项目结构

```text
TradeScout-MCP/
├── README.md              # Bilingual docs & quick start
├── requirements.txt       # Dependencies
├── scout.py               # Core engine + CLI (single & CSV batch)
├── mcp_server.py          # MCP tools for AI Agents
├── sample_input.csv       # Anonymized sample lead list (replace with your own)
├── sample_research_results.csv  # Real anonymized A/B/C research output
├── .env.example           # Environment variable template
└── LICENSE                # MIT
```

---

## Roadmap

- [x] Website fetch + DuckDuckGo snippet fallback
- [x] JSON structured extraction + score/tier consistency
- [x] Verified public contacts only (anti-hallucination)
- [x] CLI single / CSV batch / JSON output + MCP Server
- [x] Gemini + any OpenAI-compatible backend (Agnes / OpenRouter / DeepSeek / OpenAI)
- [x] Real anonymized A/B/C benchmark sample
- [ ] Industry-specific scoring rule packs (machinery, auto parts, hardware, chemicals)
- [ ] Hosted API & no-API-key cloud version
- [ ] Airtable / Google Sheets one-click templates

## Compliance & disclaimer / 合规说明

Only reads publicly accessible website pages and public search snippets. Respect target sites' terms and robots policies, and follow applicable data-protection rules (e.g. GDPR) when storing or contacting leads. The generated email draft is a starting point — review it before sending.

---

## 不想自己配服务器和 API？/ Need a managed setup?

开源版永久免费，适合自己动手跑。**如果你或你的团队想直接上手用：**

- ☁️ **云端托管版 / 免配 API 版**（按月订阅或按条数计费）
- 🛠️ **代部署服务**（帮你在 VPS / 1Panel / 阿里云部署好，接通 Airtable + Make.com / n8n）
- 📦 **行业定制评分规则包**（机械制造、汽配、五金、化工等）

欢迎提 Issue 或在 GitHub Profile 联系我，也欢迎 PR 新的行业规则包。

---

**Built for exporters who would rather sell than copy-paste emails.** ⭐ Star to support the project.
