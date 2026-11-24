import pytest

from mcp_gateway.tokens import InvalidToken, Sealer

OLD, NEW = b"o" * 32, b"n" * 32


class Clock:
	def __init__(self):
		self.value = 1_000_000.0

	def __call__(self):
		return self.value


def test_seal_and_open():
	sealer = Sealer({"k1": NEW}, "k1")
	claims = sealer.open("access", sealer.seal("access", {"site": "acme.example.com"}, ttl=60))
	assert claims["site"] == "acme.example.com"
	assert claims["typ"] == "access"


def test_token_does_not_open_as_another_purpose():
	sealer = Sealer({"k1": NEW}, "k1")
	with pytest.raises(InvalidToken):
		sealer.open("refresh", sealer.seal("access", {}, ttl=60))


def test_expired_token_is_refused():
	clock = Clock()
	sealer = Sealer({"k1": NEW}, "k1", now=clock)
	token = sealer.seal("access", {}, ttl=60)
	clock.value += 60
	with pytest.raises(InvalidToken):
		sealer.open("access", token)


def test_changed_token_is_refused():
	sealer = Sealer({"k1": NEW}, "k1")
	token = sealer.seal("access", {}, ttl=60)
	head, key, iv, ciphertext, tag = token.split(".")
	flipped = ciphertext[:-1] + ("A" if ciphertext[-1] != "A" else "B")
	for bad in (".".join([head, key, iv, flipped, tag]), "not-a-token", ""):
		with pytest.raises(InvalidToken):
			sealer.open("access", bad)


def test_previous_key_still_opens_after_rotation():
	token = Sealer({"k0": OLD}, "k0").seal("access", {}, ttl=60)
	assert Sealer({"k1": NEW, "k0": OLD}, "k1").open("access", token)["typ"] == "access"


def test_removed_key_no_longer_opens():
	token = Sealer({"k0": OLD}, "k0").seal("access", {}, ttl=60)
	with pytest.raises(InvalidToken):
		Sealer({"k1": NEW}, "k1").open("access", token)
