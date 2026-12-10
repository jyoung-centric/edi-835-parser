import pytest

from db.models import build_claim_row
from edi_835_parser import parse_to_json


@pytest.mark.parametrize("interest", ["2.50", "-0.25", "0.00"])
def test_claim_interest_is_preserved_in_parsed_and_stored_json(tmp_path, interest):
    edi_file = tmp_path / "claim_interest.edi"
    edi_file.write_text(
        "ISA*00*          *00*          *ZZ*SENDER         *ZZ*RECEIVER       *"
        "250101*1200*^*00501*000000001*0*T*:~"
        "GS*HP*SENDER*RECEIVER*20250101*1200*1*X*005010X221A1~"
        "ST*835*0001~"
        "CLP*CLAIM1*1*100*80**12*ICN1~"
        f"AMT*I*{interest}~"
        "AMT*AU*90.00~"
        "SVC*HC:99213*100*80**1~"
        "AMT*B6*90~"
        "CLP*CLAIM2*1*100*80**12*ICN2~"
        "SE*8*0001~"
        "GE*1*1~IEA*1*000000001~",
        encoding="ascii",
    )

    parsed = parse_to_json(str(edi_file))
    with_interest, without_interest = parsed["interchange"]["transactions"][0]["CLP_loop"]

    assert with_interest["AMT"] == [
        {
            "amount_qualifier_code": "interest",
            "amount_qualifier_code_raw": "I",
            "monetary_amount": interest,
            "credit_debit_flag_code": "",
        },
        {
            "amount_qualifier_code": "coverage amount",
            "amount_qualifier_code_raw": "AU",
            "monetary_amount": "90.00",
            "credit_debit_flag_code": "",
        },
    ]
    assert with_interest["SVC_loop"][0]["AMT"][0]["amount_qualifier_code_raw"] == "B6"
    assert without_interest["AMT"] == []
    assert build_claim_row(1, with_interest)["json_clm"]["AMT"] == with_interest["AMT"]
