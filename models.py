from dataclasses import dataclass, field
import inspect
from typing import Dict

@dataclass
class Card:
	english_file: str = ""
	eng_sub_options: dict = field(default_factory=dict)
	reference_file: str = ""
	ref_sub_options: dict = field(default_factory=dict)
	jap_ref: bool = True
	shift: float = 0.0
	threshold: float = 0.0

	@classmethod
	def from_dict(cls, data):      
		return cls(**{
			k: v for k, v in data.items() 
			if k in inspect.signature(cls).parameters
		})