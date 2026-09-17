from edi_835_parser.elements.identifier import Identifier
from edi_835_parser.elements.claim_status import ClaimStatus
from edi_835_parser.elements.dollars import Dollars
from edi_835_parser.elements.claim_type import ClaimType
from edi_835_parser.segments.utilities import split_segment


class Claim:
	identification = 'CLP'

	identifier = Identifier()
	status = ClaimStatus()
	charge_amount = Dollars()
	paid_amount = Dollars()
	claim_type = ClaimType()

	def __init__(self, segment: str):
		self.segment = segment
		segment = split_segment(segment)

		self.identifier = segment[0]
		self.marker = segment[1]
		# Keep the source element as well as the parsed value.  ``status`` is
		# intentionally still the friendly Status object for object API
		# compatibility; JSON serializers use this raw value for the additive
		# ``*_raw`` fields.
		self.raw_claim_status_code = segment[2]
		self.status = segment[2]
		self.charge_amount = segment[3]
		self.paid_amount = segment[4]
		self.raw_claim_filing_indicator_code = segment[6]
		self.claim_type = segment[6]
		self.icn = segment[7]

	def __repr__(self):
		return '\n'.join(str(item) for item in self.__dict__.items())


if __name__ == '__main__':
	pass
