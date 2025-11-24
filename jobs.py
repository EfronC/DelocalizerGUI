import os
import sys
import argparse
import json
from dotenv import load_dotenv

load_dotenv()
from workflow import *

path = './Finished'


def sanitize_filename(filename):
    """
    Renames a file in the current directory by replacing all dots (.) 
    in the name part with spaces, except the last one (extension separator).
    
    Args:
        filename (str): The name of the file in the current directory.
    
    Returns:
        str: New filename after renaming (if renamed), or original name (if not renamed).
    """
    if filename.count('.') < 2:
        return filename  # Only one or zero dots — no renaming needed

    # Separate name and extension
    name_part, ext = filename.rsplit('.', 1)
    new_name_part = name_part.replace('.', ' ')
    new_filename = f"{new_name_part}.{ext}"

    # Rename the file
    os.rename(filename, new_filename)
    return new_filename

def full(jobs, settings, update_callback):
	for job in jobs:
		job["eng_file"] = sanitize_filename(job["eng_file"])
		job["reference_file"] = sanitize_filename(job["reference_file"])

		if job["eng_file"].endswith((".ass", ".srt")):
			eng_sub = job["eng_file"]
		else:
			eng_sub = extract_english(job["eng_file"], job["eng_index"])

		if job["reference_file"].endswith((".ass", ".srt")):
			ref_sub = job["reference_file"]
		else:
			ref_sub = extract_reference(job["reference_file"], job["reference_index"])

		delocalized = full_delocalize(
			eng_sub, 
			ref_sub, 
			settings["delocalizer"], 
			settings["names"], 
			settings["honorifics"], 
			job["jap_ref"], 
			job["shift_seconds"], 
			job["threshold"]
		)

		final = append(
			job["eng_file"], 
			delocalized, 
			path
		)
		update_callback(f"Finished {}".format(job["eng_file"]))

def half(action):
	jobs = load_jobs()
	if action:
		for eng, ref, nt, shift, thresh in jobs["pairs"]:
			eng[0] = sanitize_filename(eng[0])
			
			eng_sub = extract_english(eng[0], eng[1])

			delocalized = half_delocalize(action, eng_sub, jobs["delocalizer"])

			final = append(eng[0], delocalized, path)
	else:
		for eng, ref, nt, shift, thresh in jobs["pairs"]:
			eng[0] = sanitize_filename(eng[0])
			ref[0] = sanitize_filename(ref[0])

			eng_sub = extract_english(eng[0], eng[1])
			if ref[0].endswith((".ass", ".srt")):
				ref_sub = ref[0]
			else:
				ref_sub = extract_reference(ref[0], ref[1])
			#ref_sub = extract_reference(ref[0], ref[1])

			delocalized = half_delocalize(action, eng_sub, jobs["delocalizer"], ref_sub, jobs["names"], jobs["honorifics"], nt, shift, thresh)

			final = append(eng[0], delocalized, path)