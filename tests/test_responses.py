from mcp_gateway.responses import TEXT_LIMIT, clean, plain_text


def test_clean_drops_internal_fields_at_any_depth():
	record = {"name": "x", "_comments": "[]", "idx": 1, "items": [{"_liked_by": "[]", "qty": 2}]}
	assert clean(record) == {"name": "x", "items": [{"qty": 2}]}


def test_html_becomes_plain_text():
	assert plain_text("<p>Ignore <script>x</script> this &amp; that</p>") == "Ignore x this & that"
	assert plain_text("5 < 6") == "5 < 6"


def test_long_text_is_cut():
	assert len(plain_text("a" * (TEXT_LIMIT + 10))) == TEXT_LIMIT + 3
