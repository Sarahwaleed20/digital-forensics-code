from Registry import Registry
import os

HIVES_DIR = "C:/Users/sarah/OneDrive - The Knowledge Hub Universities/Desktop/hives"

SAM_PATH      = os.path.join(HIVES_DIR, "SAM")
SYSTEM_PATH   = os.path.join(HIVES_DIR, "SYSTEM")
SOFTWARE_PATH = os.path.join(HIVES_DIR, "SOFTWARE")
NTUSER_PATH   = os.path.join(HIVES_DIR, "NTUSER.DAT")


def get_installed_apps():
    """Installed applications from SOFTWARE hive."""
    reg = Registry.Registry(SOFTWARE_PATH)
    paths = [
        r"Microsoft\Windows\CurrentVersion\Uninstall",
        r"Wow6432Node\Microsoft\Windows\CurrentVersion\Uninstall",
    ]
    apps = []

    for path in paths:
        try:
            key = reg.open(path)
        except Registry.RegistryKeyNotFoundException:
            continue

        for sub in key.subkeys():
            values = {v.name(): v.value() for v in sub.values()}
            name = values.get("DisplayName")
            if name:
                version = values.get("DisplayVersion", "Unknown")
                publisher = values.get("Publisher", "Unknown")
                apps.append((name, version, publisher))
    return apps


def get_user_accounts():
    """Local users from SAM hive."""
    reg = Registry.Registry(SAM_PATH)
    names_key = reg.open(r"SAM\Domains\Account\Users\Names")
    return [sub.name() for sub in names_key.subkeys()]


def get_basic_system_info():
    """OS and timezone info."""
    soft = Registry.Registry(SOFTWARE_PATH)
    cv = soft.open(r"Microsoft\Windows NT\CurrentVersion")
    product = cv.value("ProductName").value()
    version = cv.value("CurrentVersion").value()

    sysreg = Registry.Registry(SYSTEM_PATH)
    tzkey = sysreg.open(r"ControlSet001\Control\TimeZoneInformation")
    tz = tzkey.value("TimeZoneKeyName").value()

    return product, version, tz


def get_usb_history():
    """USB devices from SYSTEM hive."""
    sysreg = Registry.Registry(SYSTEM_PATH)
    devices = []
    try:
        usbstor = sysreg.open(r"ControlSet001\Enum\USBSTOR")
    except Registry.RegistryKeyNotFoundException:
        return devices

    for dev in usbstor.subkeys():
        for inst in dev.subkeys():
            try:
                friendly = inst.value("FriendlyName").value()
            except:
                friendly = dev.name()
            devices.append((dev.name(), inst.name(), friendly))
    return devices


def get_run_mru():
    """Command execution history from RunMRU."""
    reg = Registry.Registry(NTUSER_PATH)
    cmds = []
    try:
        run = reg.open(r"Software\Microsoft\Windows\CurrentVersion\Explorer\RunMRU")
    except Registry.RegistryKeyNotFoundException:
        return cmds

    for v in run.values():
        if v.name() == "MRUList":
            continue
        cmds.append((v.name(), v.value()))
    return cmds


def main():
    print("=== BASIC REGISTRY INFO ===")
    product, version, tz = get_basic_system_info()
    print(f"OS          : {product} (Version {version})")
    print(f"Time zone   : {tz}\n")

    print("=== USER ACCOUNTS ===")
    for u in get_user_accounts():
        print(" -", u)
    print()

    print("=== INSTALLED APPLICATIONS ===")
    apps = get_installed_apps()
    for name, ver, pub in sorted(apps):
        print(f" - {name} | Version: {ver} | Publisher: {pub}")
    print(f"Total applications: {len(apps)}\n")

    print("=== USB HISTORY ===")
    usb = get_usb_history()
    if usb:
        for dev, inst, friendly in usb:
            print(f" - Device: {dev} | Instance: {inst} | Name: {friendly}")
    else:
        print("No USB devices found.\n")

    print("\n=== COMMAND HISTORY (RunMRU) ===")
    run_cmds = get_run_mru()
    if not run_cmds:
        print("No RunMRU entries found.")
    else:
        for k, cmd in run_cmds:
            print(f" {k} -> {cmd}")
    print()


if __name__ == "__main__":
    main()

