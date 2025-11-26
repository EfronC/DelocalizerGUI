import os
import sys
import argparse
import json
import time
from dotenv import load_dotenv

load_dotenv()
from workflow import *

path = './Finished'

summary_string = """\nSummary:\n
\t- Job type: {}\n
\t- Number of jobs: {}\n
\t- Delocalizer file: {}\n
\t- Names file: {}\n
\t- Honorifics file: {}"""

def check_pause_cancel_event(stop_event, pause_event):
    # Stop support
    if stop_event.is_set():
        log("⛔ Process cancelled", "warning")
        return True

    # Pause support
    while not pause_event.is_set():

        if stop_event.is_set():
            log("⛔ Process cancelled while paused", "warning")
            return True

        time.sleep(0.1)

    return False



def selector(work, log, progress, stop_event, pause_event):
    if stop_event.is_set():
        return

    log("Starting job with key {}".format(work["key"]), "info")

    total = len(work["jobs"])
    counter = 0
    options = {key:work[key] for key in ("delocalizer", "names", "honorifics")}

    log(summary_string.format(work["job_type"], total, work["delocalizer"], work["names"], work["honorifics"]), "info")

    for job in work["jobs"]:
        counter += 1

        action = check_pause_cancel_event(stop_event, pause_event)
        if action:
            return

        # Actual work
        status = tools[work["job_type"]](options, job, log, stop_event, pause_event)
        if not status:
            return

        # Log and progress
        log(f"Processed step {counter}/{total}", "info")
        progress(counter / total)

    log("✅ Finished successfully", "success")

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

def full(options, job, log, stop_event, pause_event):
    log("File: {}".format(job["eng_file"]), "info")

    log("Sanitizing filenames...", "info")
    job["eng_file"] = sanitize_filename(job["eng_file"])
    job["reference_file"] = sanitize_filename(job["reference_file"])

    action = check_pause_cancel_event(stop_event, pause_event)
    if action:
        return False

    if job["eng_file"].endswith((".ass", ".srt")):
        eng_sub = job["eng_file"]
    else:
        log("Extracting subtitle...", "info")
        eng_sub = extract_english(job["eng_file"], job["eng_index"])

    action = check_pause_cancel_event(stop_event, pause_event)
    if action:
        return False

    if job["reference_file"].endswith((".ass", ".srt")):
        ref_sub = job["reference_file"]
    else:
        log("Extracting reference...", "info")
        ref_sub = extract_reference(job["reference_file"], job["reference_index"])

    action = check_pause_cancel_event(stop_event, pause_event)
    if action:
        return False

    log("Processing...", "info")
    delocalized = full_delocalize(
        eng_sub, 
        ref_sub, 
        options["delocalizer"], 
        options["names"], 
        options["honorifics"], 
        job["jap_ref"], 
        job["shift_seconds"], 
        job["threshold"]
    )

    action = check_pause_cancel_event(stop_event, pause_event)
    if action:
        return False

    log("Appending subtitle...", "info")
    final = append(
        job["eng_file"], 
        delocalized, 
        path
    )
    log("Finished {}".format(job["eng_file"]), "success")

    return True

def delocalize_only(options, job, log, stop_event, pause_event):
    log("File: {}".format(job["eng_file"]), "info")

    log("Sanitizing filenames...", "info")    
    job["eng_file"] = sanitize_filename(job["eng_file"])

    action = check_pause_cancel_event(stop_event, pause_event)
    if action:
        return False

    if job["eng_file"].endswith((".ass", ".srt")):
        eng_sub = job["eng_file"]
    else:
        log("Extracting subtitle...", "info")
        eng_sub = extract_english(job["eng_file"], job["eng_index"])

    action = check_pause_cancel_event(stop_event, pause_event)
    if action:
        return False

    log("Processing...", "info")
    delocalized = delocalize(eng_sub, options["delocalizer"])

    action = check_pause_cancel_event(stop_event, pause_event)
    if action:
        return False

    log("Appending subtitle...", "info")
    final = append(eng_sub, delocalized, path)

    log("Finished {}".format(job["eng_file"]), "success")

    return True

def honorify_only(options, job, log, stop_event, pause_event):
    log("File: {}".format(job["eng_file"]), "info")

    log("Sanitizing filenames...", "info")   
    job["eng_file"] = sanitize_filename(job["eng_file"])
    job["reference_file"] = sanitize_filename(job["reference_file"])

    action = check_pause_cancel_event(stop_event, pause_event)
    if action:
        return False

    if job["eng_file"].endswith((".ass", ".srt")):
        eng_sub = job["eng_file"]
    else:
        log("Extracting subtitle...", "info")
        eng_sub = extract_english(job["eng_file"], job["eng_index"])

    action = check_pause_cancel_event(stop_event, pause_event)
    if action:
        return False

    if job["reference_file"].endswith((".ass", ".srt")):
        ref_sub = job["reference_file"]
    else:
        log("Extracting reference...", "info")
        ref_sub = extract_reference(job["reference_file"], job["reference_index"])

    action = check_pause_cancel_event(stop_event, pause_event)
    if action:
        return False

    log("Processing...", "info")
    delocalized = honorize(
        eng_sub,
        ref_sub,
        options["names"],
        options["honorifics"], 
        job["jap_ref"], 
        job["shift_seconds"], 
        job["threshold"]
    )

    action = check_pause_cancel_event(stop_event, pause_event)
    if action:
        return False

    log("Appending subtitle...", "info")
    final = append(eng_sub, delocalized, path)

    log("Finished {}".format(job["eng_file"]), "success")

    return True

tools = {
    "full": full,
    "delocalize": delocalize_only,
    "honorify": honorify_only
}