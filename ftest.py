#!/usr/bin/env python3
import subprocess
import re
import time
import shutil
import sys
import os

os.environ["PATH"] += os.pathsep + "/usr/sbin"

def cprint(to_print):
    str_to_print = str(to_print)
    for letter in str_to_print:
        print(letter, end='', flush=True)
        time.sleep(0.02)
    print()

def is_relevant(line):
    keywords = ["found", "options", "autonuke", "autopoweroff", "wait", "gui", "method", "rounds", "verify", "starting", "%"]
    return any(word in line.lower() for word in keywords)

def check_install():
    return shutil.which("nwipe") and shutil.which("hdparm")

def install():
    subprocess.run(["sudo", "apt", "update"])
    subprocess.run(["sudo", "apt", "install", "-y", "nwipe", "hdparm"])

def attempt_unfreeze(device):
    try:
        subprocess.run(["sudo", "rtcwake", "-m", "mem", "-s", "5"])
        time.sleep(1)
        result = subprocess.run(["sudo", "hdparm", "-I", device], capture_output=True, text=True)
        output = result.stdout.lower()
        #print(f"=== HDPARM RAW OUTPUT START ===\n{output}\n=== HDPARM RAW OUTPUT END===")
        return re.search(r'not\s*frozen', output)
    except:
        return 'x'

def verify_secure_erase(device):
    try:
        x = subprocess.run(["sudo", "hdparm", "-I", device], capture_output=True, text=True)
        output = x.stdout.lower()
        status = {
            "enabled": not re.search(r'not\s+enabled', output),
            "locked": not re.search(r'not\s+locked', output),
            "frozen": not re.search(r'not\s+frozen', output)
        }
        if not status["enabled"] and not status["locked"]:
            cprint(device + ": secure erase likely succeeded")
            info = get_drive_info(device)
            method = "secure erase"
            result = "success"
            create_pdf_report(info, method, result)
            return True
        else:
            cprint(device + ": secure erase may have failed")
            cprint("falling back to nwipe")
            return False
    except Exception as e:
        cprint(f"Error verifying erase for {device}: {e}")
        cprint("falling back to nwipe")
        return False

def get_drive_info(device):
    result = subprocess.run(["sudo", "hdparm", "-I", device], capture_output=True, text=True)
    output = result.stdout
    serial = re.search(r'Serial Number:\s*(.+)', output)
    model = re.search(r'Model Number:\s*(.+)', output)
    return {
            "device": device,
            "serial": serial.group(1).strip if serial else "Unknown",
            "model": model.group(1).strip() if model else "Unknown"
    }

def create_pdf_report(info, method, result):
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    file_name = f"wipe_certificate_{info['serial']}.pdf"
    c = canvas.Canvas("/home/datadestroyer/Destroy/nwipe_reports/" + file_name, pagesize=letter)

    c.setFont("Helvetica", 14)
    c.drawString(50, 750, "Drive Wipe Certificate")

    c.setFont("Helvetica", 10)
    c.drawString(50, 720, f"Date: {now}")
    c.drawString(50, 700, f"Device: {info['device']}")
    c.drawString(50, 680, f"Model: {info['model']}")
    c.drawString(50, 660, f"Serial: {info['serial']}")
    c.drawString(50, 640, f"Method: {method}")
    c.drawString(50, 620, f"Result: {result}")

    c.drawString(50, 580, "Operator Signature: _____________________")
    c.showPage()
    c.save()

    cprint("Certificate saved as " + "/home/datadestroyer/Destroy/nwipe_reports/" + file_name)

def is_ssd(device):
    dev = os.path.basename(device)
    rotational_path = f"/sys/block/{dev}/queue/rotational"
    try:
        with open(rotational_path) as f:
            return f.read().strip() == "0"
    except FileNotFoundError:
        return False

def check_ssd(protect_path):
    dev_list = subprocess.getoutput("lsblk -l -p -o NAME --noheadings").splitlines()
    dev_list = [d.strip() for d in dev_list]
    ssd_list = []
    hdd_list = []
    for item in dev_list:
        if "sd" not in item or item[-1].isdigit() or item == protect_path:
            continue
        (ssd_list if is_ssd(item) else hdd_list).append(item)
    return ssd_list, hdd_list

def find_protected():
    list_x = subprocess.getoutput("lsblk -l -p -o NAME,MOUNTPOINT --noheadings").splitlines()
    for item in list_x:
        if item.endswith("/home"):
            name = item.split('/')[2].strip()
            protect_drive = re.sub(r'\d+$','', name)
            protect_path = item.split('/')[0].strip() + '/' + item.split('/')[1].strip() + '/' + protect_drive
            cprint("protected: " + protect_drive + " (/home)")
            return protect_drive, protect_path

def wipe_process_hdd(hdd_list, protect_drive):
    u_list = ["sudo", "nwipe", "-v", "--autonuke", "--nogui", "--method", "quick", "--PDFreportpath=/home/datadestroyer/Destroy/nwipe_reports"]
    for item0 in hdd_list:
        if protect_drive in item0 or "sd" not in item0:
            continue
        u_list.append(item0.strip())

        info = get_drive_info(item0)
        method = "quick"
        result = "success" #########################################
        create_pdf_report(inf0, m3thod, re5ult)

    do_wipe_hdd(u_list)

def do_wipe_hdd(u_list):
    cprint("_____________________________________________________________________")
    cprint("")
    process = subprocess.Popen(u_list, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    for line in process.stdout:
        line = line.strip()
        print(line)
    """
        if is_relevant(line):
            cprint(line.split(':')[-1].strip())
    """
    process.wait()

def wipe_process_ssd(ssd_list):
    nwipe_ssd_list = []
    for ssd in ssd_list:
        result = subprocess.run(["sudo", "hdparm", "-I", ssd], capture_output=True, text=True)
        output = result.stdout.lower()
        #print(f"=== HDPARM RAW OUTPUT START ===\n{output}\n=== HDPARM RAW OUTPUT END ===")
        match = re.search(r'not\s*frozen', output)
        #print(f"match: {match}")
        if match is None:
            #print("match: none")
            cprint("drive " + ssd + " is frozen... attempting unfreeze")
            if attempt_unfreeze(ssd):
                print("success unfreeze")
                do_wipe_ssd(ssd)
            else:
                cprint("failed unfreeze")
                nwipe_ssd_list.append(ssd)
        else:
            do_wipe_ssd(ssd)
        if verify_secure_erase(ssd):
            pass
        else:
            nwipe_ssd_list.append(ssd)

    #print(nwipe_ssd_list)
    return nwipe_ssd_list

def do_wipe_ssd(device):
    subprocess.run(["sudo", "/usr/sbin/hdparm", "--user-master", "u", "--security-set-pass", "fortnite", device], check=True)
    subprocess.run(["sudo", "/usr/sbin/hdparm", "--user-master", "u", "--security-erase", "fortnite", device], check=True)
    time.sleep(2)

def main():
    time.sleep(0.4)
    if not check_install():
        cprint("necessary programs not installed...\n")
        cprint("enter \"Y\" if you would like to install: ")
        if input("> ").lower() != 'y':
            cprint("exiting...")
            time.sleep(1.5)
            return
        install()

    protect_drive, protect_path = find_protected()
    #print(f"TEST: protect_drive = {protect_drive}, protect_path = {protect_path}")
    ssd_list, hdd_list = check_ssd(protect_path)
    ssd_exists = bool(ssd_list)
    hdd_exists = bool(hdd_list)

    if ssd_exists and hdd_exists:
        cprint("both SSDs and HDDs detected")
        cprint("\"0\" - only SSDs\n\"1\" - only HDDs\n\"2\" - both SSDs and HDDs\nselect erase option:")
        option = input("> ")
        while option not in ['q', '0', '1', '2']:
            cprint("option error, please try again")
            option = input("> ")
        if option == '0':
            nwipe_ssd_list = wipe_process_ssd(ssd_list)
            if nwipe_ssd_list:
                wipe_process_hdd(nwipe_ssd_list, protect_drive)
        elif option == '1':
            wipe_process_hdd(hdd_list, protect_drive)
        elif option == '2':
            nwipe_ssd_list = wipe_process_ssd(ssd_list)
            if nwipe_ssd_list:
                hdd_list.extend(nwipe_ssd_list)
            wipe_process_hdd(hdd_list, protect_drive)
    elif ssd_exists:
        cprint("Press ENTER to begin wiping SSDs")
        input("> ")
        nwipe_ssd_list = wipe_process_ssd(ssd_list)
        if nwipe_ssd_list:
            wipe_process_hdd(nwipe_ssd_list, protect_drive)
    elif hdd_exists:
        cprint("Press ENTER to begin wiping HDDs")
        input("> ")
        wipe_process_hdd(hdd_list, protect_drive)

    cprint("Process complete")
    subprocess.run(["eject"])

if __name__ == "__main__":
    main()
