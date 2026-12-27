"""Starter projects. Suggestions are drafts. No approval or test is pre-populated."""

from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def starter(kind, name, idea, lang):
    def t(zh, en):
        return zh if lang == "zh" else en

    def case(title, task, steps):
        return {"title": title, "task": task, "steps": steps, "done": False}

    if kind == "inbox":
        actor = t(
            "收集试用反馈的产品负责人", "A product lead collecting trial feedback"
        )
        goal = t(
            "不离开当前页面就能登记反馈并确认处理结果。",
            "Capture feedback and resolve it on a single screen.",
        )
        metric = t(
            "首次使用者在 30 秒内登记并完成一条反馈。",
            "A first-time user can log and resolve one item in 30 seconds.",
        )
        flow = t(
            "填写反馈 → 提交 → 查看待处理数量 → 标记完成",
            "Type feedback → submit → inspect queue → resolve",
        )
        model = t(
            "内存列表保存编号、标题和处理状态。刷新会清空。",
            "Session-only list of identifiers, titles and states. Reload resets it.",
        )
        limit = t(
            "暂不包含多人共享、账号和云同步。",
            "No accounts, shared inbox or cloud sync in this iteration.",
        )
        body = """<form id="form">
<label for="entry">@@entry@@</label><input id="entry" maxlength="140" autocomplete="off">
<button id="add">@@save@@</button><span id="status" role="alert"></span>
</form>
<section>@@pending@@ <strong id="count">0</strong><div id="items"></div></section>
<footer>@@hint@@</footer>
<script>
const input=document.querySelector('#entry');
const items=document.querySelector('#items');
const statusLine=document.querySelector('#status');
function recount(){document.querySelector('#count').textContent=items.childElementCount}
document.querySelector('#form').onsubmit=e=>{
  e.preventDefault();
  const value=input.value.trim();
  if(!value){statusLine.textContent='@@empty@@';input.focus();return}
  statusLine.textContent='';
  const row=document.createElement('article'), text=document.createElement('span');
  text.textContent=value;
  const done=document.createElement('button');
  done.textContent='@@done@@';done.className='resolve';
  done.onclick=()=>{row.remove();recount();input.focus()};
  row.append(text,done);items.prepend(row);input.value='';input.focus();recount();
};
</script>"""
        words = {
            "entry": t("有什么可以改进？", "What should we improve?"),
            "save": t("登记反馈", "Add feedback"),
            "pending": t("待处理", "Pending"),
            "empty": t("请填写反馈", "Enter feedback"),
            "done": t("完成", "Resolve"),
            "hint": t(
                "本次会话内有效，刷新页面将清空列表。",
                "This list resets when the page reloads.",
            ),
        }
        for key, value in words.items():
            body = body.replace("@@" + key + "@@", value)
        cases = [
            case(
                t(
                    "登记反馈后显示内容和待处理数量",
                    "Show a new item and update the pending count",
                ),
                t("实现反馈表单与列表渲染", "Implement capture and list rendering"),
                "fill #entry Add export\nclick #add\ntext #items Add export\nequals #count 1",
            ),
            case(
                t("空白反馈不可提交并提示原因", "Reject empty input and explain why"),
                t("校验输入并处理错误", "Validate input and announce errors"),
                "click #add\nequals #status " + words["empty"] + "\ncount article 0",
            ),
            case(
                t("处理完反馈后队列归零", "Resolve an item and return to zero"),
                t("实现处理动作和数量更新", "Implement resolution and count update"),
                "fill #entry Test\nclick #add\nclick .resolve\nequals #count 0\ncount article 0",
            ),
        ]
        brand = "FEEDBACK / 01"
    elif kind == "estimate":
        actor = t(
            "评估项目可行性的个人开发者", "A developer evaluating delivery feasibility"
        )
        goal = t(
            "输入工时和日投入，立即获得最短工作日及人工成本。",
            "Estimate delivery days and labor cost from available hours.",
        )
        metric = t(
            "用户在一分钟内算出计划工期和成本，并能调整假设。",
            "Estimate delivery time and cost and revise assumptions in under a minute.",
        )
        flow = t(
            "填工时、日投入与单价 → 估算 → 调整参数重算",
            "Enter hours, capacity and rate → estimate → revise",
        )
        model = t(
            "三个数字输入，工作日向上取整，金额保留两位小数。",
            "Three numeric inputs, days rounded up, costs to two decimals.",
        )
        limit = t(
            "不考虑节假日、税费和多人并行。", "Exclude tax, holidays and parallel work."
        )
        body = """<form id="form" novalidate>
<label>@@hours@@<input id="hours" type="number" value="20"></label>
<div class="grid"><label>@@daily@@<input id="daily" type="number" value="6"></label>
<label>@@rate@@<input id="rate" type="number" value="100"></label></div>
<button id="calc">@@calc@@</button><span id="status" role="alert"></span></form>
<section class="grid" aria-live="polite"><div>@@days@@<br><strong id="days">—</strong></div>
<div>@@cost@@<br><strong id="cost">—</strong></div></section>
<footer>@@hint@@</footer>
<script>
const get=id=>document.getElementById(id);
get('form').onsubmit=e=>{
  e.preventDefault();
  const [h,d,r]=['hours','daily','rate'].map(id=>get(id).valueAsNumber);
  const ok=h>0 && d>0 && d<=24 && r>=0 && Number.isFinite(h/d) && Number.isFinite(h*r);
  get('status').textContent=ok?'':'@@err@@';
  get('days').textContent=ok?String(Math.ceil(h/d)):'—';
  get('cost').textContent=ok?(h*r).toFixed(2):'—';
};
</script>"""
        words = {
            "hours": t("总工时", "Total hours"),
            "daily": t("每日可用工时", "Hours per day"),
            "rate": t("每小时成本", "Hourly cost"),
            "calc": t("计算", "Calculate"),
            "days": t("预计工作日", "Working days"),
            "cost": t("人工成本", "Labor cost"),
            "hint": t(
                "工期按整天向上取整，成本按实际工时计算。",
                "Delivery rounds up to whole days. Cost uses actual hours.",
            ),
            "err": t("请检查工时、日投入和单价", "Check hours, capacity and rate"),
        }
        for key, value in words.items():
            body = body.replace("@@" + key + "@@", value)
        cases = [
            case(
                t(
                    "20 小时、每天 6 小时需要 4 天",
                    "20 hours at 6 per day needs 4 days",
                ),
                t("实现工期向上取整", "Round up to working days"),
                "fill #hours 20\nfill #daily 6\nclick #calc\nequals #days 4",
            ),
            case(
                t("2.5 小时乘 100 的成本为 250.00", "2.5 hours at 100 costs 250.00"),
                t("计算金额并保留两位小数", "Format total cost to two decimals"),
                "fill #hours 2.5\nfill #rate 100\nclick #calc\nequals #cost 250.00",
            ),
            case(
                t(
                    "日投入为零时不显示错误估算",
                    "No misleading estimate when daily capacity is zero",
                ),
                t("非法输入清空结果并提示", "Reset invalid results and show an error"),
                "click #calc\nfill #daily 0\nclick #calc\nequals #days —\nequals #status "
                + words["err"],
            ),
        ]
        brand = "PLANNING / 01"
    else:
        actor = goal = metric = flow = model = limit = ""
        body = '<section><p id="intro">' + escape(idea) + "</p></section>"
        cases = [case("", "", "")]
        brand = "PROTOTYPE"
    source = (ROOT / "templates/page.html").read_text(encoding="utf-8")
    source = (
        source.replace("@@lang@@", lang)
        .replace("@@brand@@", brand)
        .replace("@@body@@", body)
        .replace("@@name@@", escape(name))
    )
    return {
        "requirements": {
            "idea": idea,
            "actor": actor,
            "goal": goal,
            "metric": metric,
            "scope": limit,
            "cases": cases,
        },
        "plan": {
            "choice": "A",
            "a": t(
                "独立 HTML 应用，直接在浏览器运行，数据留在本机。",
                "A self-contained HTML app with local data.",
            ),
            "b": t(
                "托管服务配合共享数据库，支持跨设备协同，需维护后端。",
                "Hosted service and shared database for cross-device use, with ongoing operations.",
            ),
            "reason": t(
                "先用离线版本验证核心路径，确认有协同需求再投入服务端。",
                "Validate the offline flow before investing in a shared service.",
            )
            if kind != "custom"
            else "",
            "risk": t(
                "刷新会丢失临时数据，界面需明确告知限制。",
                "Transient data can disappear on refresh. Explain the limitation.",
            )
            if kind != "custom"
            else "",
            "hours": 8,
            "capacity": 4,
            "rate": 100,
            "budget": 1000,
            "owner": "",
        },
        "design": {
            "flow": flow,
            "model": model,
            "errors": t(
                "校验输入，错误就地显示；键盘可以完成主流程；手机上不横向滚动。",
                "Validate input inline, allow keyboard use and avoid horizontal scrolling on phones.",
            )
            if kind != "custom"
            else "",
            "cases": [{k: v for k, v in c.items() if k != "done"} for c in cases],
        },
        "build": {"source": source, "notes": "", "completed": []},
    }
