import re
from typing import Dict, List, Optional
from urllib.parse import urljoin
from parsel import Selector


class HenanParser:
    def __init__(self) -> None:
        self._content_nodes = [
            "div#content",
            "div#article-content",
            "div.article-content",
            "div#mainContent",
            "div.content",
            "div.ewb-info-con",
            "div.infocontent",
            "div.info-content",
            "div.ewb-right",
            "article",
            "div#main",
        ]

    def _extract_content(self, sel: Selector) -> str:
        for n in self._content_nodes:
            t = sel.css(n).xpath("string(.)").get()
            if t and t.strip():
                return " ".join(t.split())
        t = sel.xpath("string(//body)").get() or ""
        return " ".join(t.split())

    def _extract_attachments(self, sel: Selector, base_url: str) -> List[str]:
        hrefs = sel.css("a::attr(href)").getall() or []
        exts = (".pdf", ".doc", ".docx", ".zip")
        links: List[str] = []
        for h in hrefs:
            if any(h.lower().endswith(e) for e in exts):
                links.append(urljoin(base_url or "https://hnsggzyjy.henan.gov.cn/", h))
        # dedupe
        return list(dict.fromkeys(links))

    def _extract_manager(self, text: str) -> Optional[str]:
        labels = ["项目经理", "项目负责人", "项目总监", "项目管理负责人"]
        for lab in labels:
            m = re.search(rf"{lab}[:：]?\s*([^\s，。,；;（）()]+)", text)
            if m:
                val = m.group(1)
                if 2 <= len(val) <= 20:
                    return val
        return None

    def _extract_win_amount(self, sel: Selector, text: str) -> Optional[str]:
        # Strategy A: Table-First
        header_tokens = ["金额", "报价", "总价", "合同价", "合同金额", "投标报价", "最终报价", "成交价", "预算金额", "控制价", "预算价", "最高限价"]
        for table in sel.css("table"):
            rows = table.css("tr")
            if not rows:
                rows = table.xpath(".//tr")
            if not rows:
                continue
            header_cells = rows[0].css("th,td")
            if not header_cells:
                header_cells = rows[0].xpath(".//th|.//td")
            headers: List[str] = []
            for hc in header_cells:
                hv = hc.xpath("string(.)").get(default="").strip()
                headers.append(hv)
            idx = -1
            for i, h in enumerate(headers):
                if any(tok in h for tok in header_tokens):
                    idx = i
                    break
            if idx < 0:
                # No clear header; scan all cells for a numeric with unit
                for r in rows:
                    cells_any = r.css("td,th") or r.xpath(".//td|.//th")
                    for c in cells_any:
                        cell_text_any = c.xpath("string(.)").get(default="").strip()
                        mnum_any = re.search(r"([0-9]{1,3}(?:,[0-9]{3})*(?:\.[0-9]+)?)\s*(万元|万|元)?", cell_text_any)
                        if mnum_any:
                            num = mnum_any.group(1)
                            unit = mnum_any.group(2) or ""
                            return f"{num}{unit}"
                continue
            header_hint = headers[idx] if idx >= 0 and idx < len(headers) else ""
            unit_hint = "万元" if ("万元" in header_hint or "万" in header_hint) else ("元" if "元" in header_hint else "")
            for r in rows[1:]:
                cells = r.css("td,th")
                if not cells:
                    cells = r.xpath(".//td|.//th")
                texts: List[str] = []
                for c in cells:
                    texts.append(c.xpath("string(.)").get(default="").strip())
                if idx < len(texts):
                    cell_text = texts[idx]
                    mnum = re.search(r"([0-9]{1,3}(?:,[0-9]{3})*(?:\.[0-9]+)?)\s*(万元|万|元)?", cell_text)
                    if mnum:
                        num = mnum.group(1)
                        unit = mnum.group(2) or unit_hint
                        return f"{num}{unit}"
        # Strategy B: Relaxed Regex over full text
        relaxed = re.compile(
            r"(中标金额|中标价|成交价|中标总价|报价|预算金额|合同金额|投标报价)\D{0,100}?([0-9]{1,3}(?:,[0-9]{3})*(?:\.[0-9]+)?)\s*(元|万元)?",
            re.IGNORECASE | re.UNICODE | re.DOTALL,
        )
        m = relaxed.search(text or "")
        if m:
            num = m.group(2)
            unit = m.group(3) or ""
            return f"{num}{unit}"
        return None

    def parse(self, html_content: str, base_url: str, sub_type: Optional[str] = None) -> Dict[str, object]:
        sel = Selector(html_content or "")
        content = self._extract_content(sel)
        win_amount_raw = self._extract_win_amount(sel, content)
        manager_raw = self._extract_manager(content)
        attachments = self._extract_attachments(sel, base_url)
        clean_amount = self._clean_amount(win_amount_raw or "")
        clean_manager = self._clean_manager(manager_raw or "")
        return {
            "content_text": content,
            "win_amount_raw": (win_amount_raw or "") if win_amount_raw else "",
            "win_amount_value": clean_amount if clean_amount is not None else None,
            "project_manager": clean_manager if clean_manager is not None else None,
            "attachments": attachments,
        }

    def _clean_amount(self, raw: str) -> Optional[float]:
        if not raw:
            return None
        mult = 1.0
        s = raw
        if "亿" in s:
            mult = 100000000.0
        elif "万" in s:
            mult = 10000.0
        s = s.replace("￥", "").replace(",", "").replace("元", "").replace("万", "").replace("亿", "").strip()
        m = re.search(r"[0-9]+(?:\.[0-9]+)?", s)
        if not m:
            return None
        try:
            val = float(m.group(0)) * mult
        except Exception:
            return None
        if val < 100.0:
            return None
        return val

    def _clean_manager(self, raw: str) -> Optional[str]:
        if not raw:
            return None
        s = raw.strip()
        for p in ("项目经理", "项目负责人", "项目总监", "项目管理负责人", "：", ":"):
            s = s.replace(p, "")
        s = s.strip()
        bad_tokens = ["要求", "标准", "业绩", "及"]
        if len(s) > 10:
            return None
        if any(t in s for t in bad_tokens):
            return None
        return s or None
