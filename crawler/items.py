from dataclasses import dataclass, asdict


@dataclass
class BaseItem:
    id: str
    site_id: str
    url: str
    title: str = ""
    publish_date: str = ""
    create_time: str = ""
    sub_type: str = ""
    industry: str = ""
    location: str = ""
    source_seed: str = ""
    def to_dict(self):
        return asdict(self)


@dataclass
class PlanNoticeItem(BaseItem):
    plan_period: str = ""
    budget_amount: str = ""
    owner_name: str = ""


@dataclass
class TenderNoticeItem(BaseItem):
    tenderer_name: str = ""
    tender_scope: str = ""
    tender_deadline: str = ""

@dataclass
class ChangeNoticeItem(BaseItem):
    change_reason: str = ""
    change_scope: str = ""
    change_date: str = ""

@dataclass
class CandidateNoticeItem(BaseItem):
    candidate_rank: str = ""
    candidate_name: str = ""
    candidate_amount: str = ""


@dataclass
class BidResultItem(BaseItem):
    winner_name: str = ""
    winning_amount: str = ""
    project_manager: str = ""
    project_manager_cert: str = ""
    contract_period: str = ""
    quality_requirements: str = ""
    project_location: str = ""


@dataclass
class ContractItem(BaseItem):
    contract_no: str = ""
    contract_amount: str = ""
    contractor_name: str = ""
