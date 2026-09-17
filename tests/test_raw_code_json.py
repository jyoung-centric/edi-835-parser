from core import parser_monkeypatch  # noqa: F401 - applies JSON mixins
from edi_835_parser.loops.claim import Claim as ClaimLoop
from edi_835_parser.loops.organization import Organization as OrganizationLoop
from edi_835_parser.loops.service import Service as ServiceLoop
from edi_835_parser.segments.amount import Amount
from edi_835_parser.segments.claim import Claim
from edi_835_parser.segments.date import Date
from edi_835_parser.segments.entity import Entity
from edi_835_parser.segments.financial_information import FinancialInformation
from edi_835_parser.segments.organization import Organization
from edi_835_parser.segments.service import Service
from edi_835_parser.segments.service_adjustment import ServiceAdjustment
from edi_835_parser.segments.trace import Trace


def test_json_keeps_existing_descriptions_and_adds_source_codes():
    service = ServiceLoop(
        service=Service("SVC*HC:99213*100*80**1"),
        dates=[Date("DTM*472*20250101")],
        amount=Amount("AMT*B6*90"),
        adjustments=[ServiceAdjustment("CAS*CO*45*20*1")],
    )
    claim = ClaimLoop(
        claim=Claim("CLP*CLAIM1*1*100*80**12*ICN1"),
        entities=[Entity("NM1*QC*1*DOE*JANE****MI*MEMBER1")],
        dates=[Date("DTM*232*20250101")],
        services=[service],
    ).to_dict()

    # Existing fields retain their prior, description-oriented values.
    assert "processed as primary" in claim["CLP"]["claim_status_code"]
    assert claim["NM1"][0]["entity_identifier_code"] == "patient"
    assert claim["NM1"][0]["identification_code_qualifier"] == "member identification number"
    assert claim["DTM"][0]["date_time_qualifier"] == "claim statement period start"
    assert claim["SVC_loop"][0]["DTM"][0]["date_time_qualifier"] == "service"

    # Additive fields preserve exactly what appeared in the 835 source.
    assert claim["CLP"]["claim_status_code_raw"] == "1"
    assert claim["CLP"]["claim_filing_indicator_code_raw"] == "12"
    assert claim["NM1"][0]["entity_identifier_code_raw"] == "QC"
    assert claim["NM1"][0]["entity_type_qualifier_raw"] == "1"
    assert claim["NM1"][0]["identification_code_qualifier_raw"] == "MI"
    assert claim["DTM"][0]["date_time_qualifier_raw"] == "232"
    assert claim["SVC_loop"][0]["SVC"]["service_type_code_raw"] == "99213"
    assert claim["SVC_loop"][0]["SVC"]["service_qualifier_raw"] == "HC"
    assert claim["SVC_loop"][0]["DTM"][0]["date_time_qualifier_raw"] == "472"
    assert claim["SVC_loop"][0]["AMT"][0]["amount_qualifier_code_raw"] == "B6"
    assert claim["SVC_loop"][0]["CAS"][0]["claim_adjustment_group_code_raw"] == "CO"
    assert claim["SVC_loop"][0]["CAS"][0]["adjustments"][0]["claim_adjustment_reason_code_raw"] == "45"


def test_transaction_level_and_n1_raw_codes_are_additive():
    bpr = FinancialInformation(
        "BPR*C*100*C*ACH*CTX*01*111*DA*123*01*999*DA*456*20250101*X*20250101"
    ).to_dict()
    n1 = OrganizationLoop(
        organization=Organization("N1*PR*PAYER*XV*001234")
    ).to_dict()["N1"]
    trn = Trace("TRN*1*CHECK1*PAYERID").to_dict()

    assert bpr["transaction_handling_code"] == "BPR"
    assert bpr["payment_method_code"] == "automatic deposit"
    assert bpr["transaction_handling_code_raw"] == "C"
    assert bpr["payment_method_code_raw"] == "ACH"
    assert n1["entity_identifier_code"] == "PR"
    assert n1["identification_code_qualifier"] == ""
    assert n1["entity_identifier_code_raw"] == "PR"
    assert n1["identification_code_qualifier_raw"] == "XV"
    assert trn["trace_type_code"] == "1"
    assert trn["trace_type_code_raw"] == "1"
