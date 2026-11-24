from html.parser import HTMLParser

DROPPED_FIELDS = ("docstatus", "idx")
TEXT_LIMIT = 4000


class TextOnly(HTMLParser):
	def __init__(self):
		super().__init__(convert_charrefs=True)
		self.parts = []

	def handle_data(self, data: str) -> None:
		self.parts.append(data)


def plain_text(value: str) -> str:
	"""Record text without HTML, cut to a length a model can read safely."""
	if "<" in value and ">" in value:
		parser = TextOnly()
		parser.feed(value)
		parser.close()
		value = " ".join(" ".join(parser.parts).split())
	return value if len(value) <= TEXT_LIMIT else value[:TEXT_LIMIT] + "..."


def clean(value):
	"""Drop internal fields and turn text into plain text, at any depth."""
	if isinstance(value, dict):
		return {
			key: clean(item)
			for key, item in value.items()
			if not str(key).startswith("_") and key not in DROPPED_FIELDS
		}
	if isinstance(value, list):
		return [clean(item) for item in value]
	if isinstance(value, str):
		return plain_text(value)
	return value
