from edi_835_parser.elements.identifier import Identifier
from edi_835_parser.elements.organization_type import OrganizationType
from edi_835_parser.segments.utilities import split_segment


class Organization:
	identification = 'N1'

	identifier = Identifier()
	type = OrganizationType()

	def __init__(self, segment: str):
		self.segment = segment
		segment = split_segment(segment)

		self.identifier = segment[0]
		self.raw_entity_identifier_code = segment[1]
		self.type = segment[1]
		self.name = segment[2]
		self.raw_identification_code_qualifier = segment[3] if len(segment) >= 4 else ''
		raw = segment[4] if len(segment) >= 5 else ''
		if raw:
			try:
				self.identification_code = int(raw)
			except (ValueError, TypeError):
				self.identification_code = raw
		else:
			self.identification_code = None

	def __repr__(self):
		return '\n'.join(str(item) for item in self.__dict__.items())


if __name__ == '__main__':
	pass
