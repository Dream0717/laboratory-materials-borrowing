from app.services.barcode import build_barcode


def test_barcode_field_has_no_plus():
    code = build_barcode("2DAreaCamera", "MV-CH120-10GC", "DA9874348")
    assert code == "2DAreaCameraMV-CH120-10GCDA9874348"
    assert "+" not in code