"""Knowledge base: what the expert system knows.

Edit this file to teach the system new faults. The inference engine
does not need to change.
"""

# Observable symptoms: name -> (category, question shown to the user)
SYMPTOMS = {
    "powers_on":       ("Power", "Does the computer turn on (lights or fans)?"),
    "outlet_works":    ("Power", "Does the wall socket work with another device?"),
    "is_laptop":       ("Power", "Is it a laptop?"),
    "charger_light":   ("Power", "Is the charger light on?"),
    "shuts_down":      ("Power", "Does it shut down suddenly while in use?"),
    "screen_image":    ("Display and startup", "Does anything appear on the screen?"),
    "beeps":           ("Display and startup", "Do you hear repeated beeps at start-up?"),
    "external_works":  ("Display and startup", "Does an external monitor show a picture?"),
    "boot_error":      ("Display and startup", "Is there a 'no boot device' or similar message?"),
    "blue_screen":     ("Display and startup", "Do blue screens (crashes) happen?"),
    "very_slow":       ("Performance", "Is the computer very slow?"),
    "disk_full":       ("Performance", "Is the system drive almost full?"),
    "disk_clicking":   ("Performance", "Does the drive make clicking noises?"),
    "popups":          ("Performance", "Do unwanted pop-ups or unknown programs appear?"),
    "hot":             ("Performance", "Does the computer feel very hot?"),
    "fan_noisy":       ("Performance", "Is the fan unusually loud?"),
    "no_internet":     ("Network", "Is there no internet connection?"),
    "others_online":   ("Network", "Do other devices on the same network have internet?"),
    "wifi_visible":    ("Network", "Can this computer see your Wi-Fi network?"),
    "ip_self_assigned": ("Network", "Does the IP address start with 169.254?"),
}


def rule(name, conditions, conclusion):
    """IF every (atom, value) condition holds THEN conclusion is true."""
    return {"name": name, "if": conditions, "then": conclusion}


YES, NO = True, False

RULES = [
    # Power
    rule("R1", [("powers_on", NO), ("outlet_works", NO)], "socket_fault"),
    rule("R2", [("powers_on", NO), ("outlet_works", YES)], "power_problem"),
    rule("R3", [("power_problem", YES), ("is_laptop", YES), ("charger_light", NO)], "charger_fault"),
    rule("R4", [("power_problem", YES), ("is_laptop", YES), ("charger_light", YES)], "battery_or_board_fault"),
    rule("R5", [("power_problem", YES), ("is_laptop", NO)], "psu_fault"),
    # Display and start-up
    rule("R6", [("powers_on", YES), ("screen_image", NO)], "no_display"),
    rule("R7", [("no_display", YES), ("beeps", YES)], "ram_fault"),
    rule("R8", [("no_display", YES), ("external_works", YES)], "screen_fault"),
    rule("R9", [("no_display", YES), ("external_works", NO), ("beeps", NO)], "graphics_or_board_fault"),
    rule("R10", [("screen_image", YES), ("boot_error", YES)], "boot_drive_problem"),
    rule("R11", [("boot_drive_problem", YES), ("disk_clicking", YES)], "drive_failing"),
    rule("R12", [("boot_drive_problem", YES), ("disk_clicking", NO)], "boot_config_fault"),
    rule("R13", [("blue_screen", YES), ("hot", NO)], "driver_or_memory_fault"),
    # Heat and performance
    rule("R14", [("hot", YES), ("fan_noisy", YES)], "cooling_fault"),
    rule("R15", [("cooling_fault", YES), ("shuts_down", YES)], "overheating"),
    rule("R16", [("hot", YES), ("shuts_down", YES)], "overheating"),
    rule("R17", [("very_slow", YES), ("disk_full", YES)], "low_disk_space"),
    rule("R18", [("very_slow", YES), ("popups", YES)], "malware"),
    rule("R19", [("disk_clicking", YES)], "drive_failing"),
    # Network
    rule("R20", [("no_internet", YES), ("others_online", NO)], "router_or_isp_fault"),
    rule("R21", [("no_internet", YES), ("others_online", YES)], "local_network_fault"),
    rule("R22", [("local_network_fault", YES), ("wifi_visible", NO)], "wifi_adapter_fault"),
    rule("R23", [("local_network_fault", YES), ("ip_self_assigned", YES)], "dhcp_fault"),
]

# Final diagnoses: atom -> (title, advice). Other conclusions are intermediate.
DIAGNOSES = {
    "socket_fault": ("Faulty wall socket or extension lead",
                     "Use a different socket. Have an electrician check the faulty one."),
    "charger_fault": ("Faulty laptop charger", "Test with a compatible charger of the same rating."),
    "battery_or_board_fault": ("Battery or motherboard fault",
                               "Try starting on the charger without the battery, if it is removable. Otherwise see a technician."),
    "psu_fault": ("Faulty power supply unit",
                  "Have the power supply tested or replaced. Do not open the power supply itself."),
    "ram_fault": ("Memory (RAM) problem", "Power off, unplug, then reseat the RAM modules."),
    "screen_fault": ("Laptop screen, cable or monitor fault",
                     "Check the display cable, then have the screen or monitor inspected."),
    "graphics_or_board_fault": ("Graphics card or motherboard fault",
                                "Reseat the graphics card if it has one, or see a technician."),
    "drive_failing": ("Storage drive is failing",
                      "Back up your files now, then replace the drive."),
    "boot_config_fault": ("Boot configuration problem",
                          "Check the boot order in BIOS/UEFI, then run start-up repair."),
    "driver_or_memory_fault": ("Driver or memory fault",
                               "Update or roll back recent drivers and run a memory test."),
    "cooling_fault": ("Cooling system problem", "Clean the vents and fan. Keep the vents unblocked."),
    "overheating": ("Overheating is shutting the computer down",
                    "Stop heavy use, clean the cooling system and check the thermal paste."),
    "low_disk_space": ("Low disk space", "Delete or move unused files and uninstall unused programs."),
    "malware": ("Possible malware infection", "Run a full antivirus scan and remove unknown programs."),
    "router_or_isp_fault": ("Router or internet provider fault",
                            "Restart the router. If it persists, contact your provider."),
    "wifi_adapter_fault": ("Wi-Fi adapter problem",
                           "Check that Wi-Fi is enabled and reinstall the adapter driver."),
    "dhcp_fault": ("No IP address from the router (DHCP)",
                   "Reconnect to the network, renew the IP address and restart the router."),
}
