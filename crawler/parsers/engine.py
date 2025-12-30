import os
import re
import yaml
from parsel import Selector


class UniversalRuleParser:
    def __init__(self, rules_root: str):
        self.rules_root = rules_root

    def load(self, site_id: str, notice_type: str):
        path = os.path.join(self.rules_root, site_id, f"{notice_type}.yaml")
        with open(path, "r", encoding="utf-8") as f:
            return yaml.safe_load(f)

    def extract(self, html: str, rule_set: dict):
        sel = Selector(html or "")
        fields = rule_set.get("fields") or {}
        out = {}
        for name, rules in fields.items():
            val = None
            if isinstance(rules, list):
                rules_sorted = sorted(rules, key=lambda x: int(x.get("priority", 0)), reverse=True)
            else:
                rules_sorted = [rules]
            for r in rules_sorted:
                if "xpath" in r:
                    v = sel.xpath(r["xpath"]).get()
                    if v:
                        val = v.strip()
                        break
                elif "regex" in r:
                    m = re.search(r["regex"], html or "", re.S)
                    if m:
                        val = (m.group(1) if m.groups() else m.group(0)).strip()
                        break
            out[name] = val
        return out
