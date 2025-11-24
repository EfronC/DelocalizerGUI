from subdeloc_tools.modules.merger import Merger
from models import Card
import os

merger = Merger()
def idsub(var):
	if var["codec_type"] == "subtitle":
		return True
	return False

def get_streams(file: str):
	merger.set_file(file)

	return merger.get_streams()

def extract_subs(streams: list):
	options = {}
	for i in streams:
		if i["codec_type"] == "subtitle":
			options[key := i.get("tags", {}).get("title", "Unknown") + "_" + str(i.get("index"))] = i["index"]

	return options

def get_mkv_data(mkv: str):
	streams = get_streams(mkv)
	subs = extract_subs(streams["streams"])
	filename = mkv.split(os.sep)[-1].split(".")[0]

	return {"filepath": mkv, "subs": subs, "filename":filename}