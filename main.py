from dataclasses import dataclass
from drafter import *
from bakery import assert_equal

# DATACLASSES

@dataclass
class VehicleSetup:
    """Stores the drivetrain specifications for one vehicle."""
    tire_diameter: float
    redline: float
    final_drive: float
    gear_ratios: list[float]

@dataclass
class GearResult:
    """Stores the calculated information for one transmission gear."""
    gear_number: int
    gear_ratio: float
    overall_ratio: float
    speed_mph: float
    engine_rpm: float
    warning: str

@dataclass
class State:
    """Stores the information used throughout the RaceGear website."""
    setups: list[VehicleSetup]
    active_setup_index: int
    target_speed: float
    results: list[GearResult]
    message: str

# CALCULATION FUNCTIONS

def calculate_speed(rpm: float, tire_diameter: float, gear_ratio: float, final_drive: float) -> float:
    """Calculates theoretical vehicle speed in miles per hour."""
    speed = (rpm * tire_diameter / (gear_ratio * final_drive * 336.135))
    return speed

def calculate_rpm(speed: float, tire_diameter: float, gear_ratio: float, final_drive: float) -> float:
    """Calculates engine RPM at a specified vehicle speed."""
    rpm = (speed * 336.135 * gear_ratio * final_drive / tire_diameter)
    return rpm

def parse_gear_ratios(gear_text: str) -> list[float]:
    """Converts comma-separated gear ratios into a list of numbers."""
    gear_parts = gear_text.split(",")
    gear_ratios = []
    for part in gear_parts:
        gear_ratios.append(float(part.strip()))
    return gear_ratios

def valid_setup(setup: VehicleSetup) -> bool:
    """Checks whether all drivetrain specifications are positive."""
    if setup.tire_diameter <= 0:
        return False
    if setup.redline <= 0:
        return False
    if setup.final_drive <= 0:
        return False
    if len(setup.gear_ratios) == 0:
        return False
    for ratio in setup.gear_ratios:
        if ratio <= 0:
            return False
    return True

def calculate_speed_results(setup: VehicleSetup) -> list[GearResult]:
    """Calculates the theoretical redline speed for every gear."""
    results = []
    for gear_number, gear_ratio in enumerate(setup.gear_ratios, start=1):
        overall_ratio = gear_ratio * setup.final_drive
        speed = calculate_speed(setup.redline, setup.tire_diameter, gear_ratio, setup.final_drive)
        result = GearResult(gear_number, gear_ratio, overall_ratio, speed, setup.redline, "")
        results.append(result)
    return results

def calculate_rpm_results(setup: VehicleSetup, target_speed: float) -> list[GearResult]:
    """Calculates the engine RPM required in every gear."""
    results = []
    for gear_number, gear_ratio in enumerate(setup.gear_ratios, start = 1):
        overall_ratio = gear_ratio * setup.final_drive
        rpm = calculate_rpm(target_speed, setup.tire_diameter, gear_ratio, setup.final_drive)
        warning = ""
        if rpm > setup.redline:
            warning = "Above redline"
        else:
            warning = "Within redline"
        result = GearResult(gear_number, gear_ratio, overall_ratio, target_speed, rpm, warning)
        results.append(result)
    return results

# ROUTE 1: HOME PAGE

@route
def index(state: State) -> Page:
    """Displays the RaceGear home page."""
    return Page(state, ["RACEGEAR",
                        "Automotive Gear Ratio and Performance Calculator",
                        "",
                        "Welcome to RaceGear!",
                        "This website helps you understand how transmission "
                        "gear ratios, final drive ratios, tire diameter, and "
                        "engine RPM affect vehicle speed.",
                        "",
                        "You can use RaceGear to:",
                        "- Calculate theoretical vehicle speed in every gear.",
                        "- Calculate engine RPM at a selected vehicle speed.",
                        "- Compare two different drivetrain configurations.",
                        "",
                        "Start by entering your vehicle specifications.",
                        "",
        Button("Enter Vehicle Setup", "vehicle_setup_page"),
        Button("View Saved Setups", "gear_results_page")])

# ROUTE 2: VEHICLE SETUP PAGE

@route
def vehicle_setup_page(state: State) -> Page:
    """Displays the form for entering vehicle specifications."""
    return Page(state, ["VEHICLE SETUP",
                        "Enter your drivetrain specifications below.",
                        "",
                        "Tire Diameter (inches):",
                        TextBox("tire_diameter", 25.0),
                        "",
                        "Engine Redline (RPM):",
                        TextBox("redline", 7000.0),
                        "",
                        "Final Drive Ratio:",
                        TextBox("final_drive", 3.73),
                        "",
                        "Transmission Gear Ratios (separated by commas):",
                        TextBox("gear_ratios","3.20, 2.10, 1.50, 1.20, 1.00, 0.80"),
                        "",
        Button("Calculate Gear Speeds", "calculate_speeds"),
        Button("Return Home", "index")])

# ROUTE 3: CALCULATE GEAR SPEEDS

@route

@route
def calculate_speeds(state: State, tire_diameter: float,
                     redline: float, final_drive: float, gear_ratios: str) -> Page:
    """Creates a vehicle setup and calculates its gear speeds."""
    ratios = parse_gear_ratios(gear_ratios)
    setup = VehicleSetup(tire_diameter, redline, final_drive, ratios)
    if valid_setup(setup):
        state.setups.append(setup)
        state.active_setup_index = len(state.setups) - 1
        state.results = calculate_speed_results(setup)
        state.message = "Vehicle setup successfully calculated!"
        return gear_results_page(state)
    else:
        state.message = ("Invalid specifications. All values must be positive.")
        return Page(state, ["INVALID VEHICLE SETUP",
                            state.message,
            Button("Try Again", "vehicle_setup_page"),
            Button("Return Home", "index")])

# ROUTE 4: GEAR RESULTS PAGE

@route
def gear_results_page(state: State) -> Page:
    """Displays the calculated speed for every transmission gear."""
    if len(state.setups) == 0:
        return Page(state, ["NO VEHICLE SETUPS FOUND",
                            "Enter your vehicle specifications to see results.",
            Button("Enter Vehicle Setup", "vehicle_setup_page"),
            Button("Return Home", "index")])
    setup = state.setups[state.active_setup_index]
    content = ["GEAR SPEED RESULTS",
               state.message,
               "",
               "Tire Diameter: " + str(setup.tire_diameter) + " inches",
               "Engine Redline: " + str(setup.redline) + " RPM",
               "Final Drive Ratio: " + str(setup.final_drive),
               "",
               "THEORETICAL SPEED AT REDLINE",
               ""]
    for result in state.results:
        content.append("Gear " + str(result.gear_number) + ": " + str(round(result.speed_mph, 2)) + " MPH")
        content.append("  Gear Ratio: " + str(result.gear_ratio))
        content.append("  Overall Ratio: " + str(round(result.overall_ratio, 3)))
        content.append("")
    content.extend(["These speeds are theoretical and do not account for "
                    "tire slip, aerodynamic drag, or engine power limitations.",
                    "",
        Button("Calculate RPM at a Speed", "rpm_page"),
        Button("Compare Another Setup", "comparison_page"),
        Button("Enter Another Vehicle", "vehicle_setup_page"),
        Button("Return Home", "index")])
    return Page(state, content)

# ROUTE 5: RPM CALCULATOR PAGE

@route
def rpm_page(state: State) -> Page:
    """Displays the form for calculating RPM at a target speed."""
    if len(state.setups) == 0:
        return Page(state, ["Please enter a vehicle setup first.",
            Button("Enter Vehicle Setup", "vehicle_setup_page")])

    return Page(state, ["ENGINE RPM CALCULATOR",
                        "Enter a vehicle speed to calculate the engine RPM "
                        "required in each gear.",
                        "",
                        "Target Vehicle Speed (MPH):",
                        TextBox("target_speed", 60.0),
                        "",
        Button("Calculate Engine RPM", "calculate_target_rpm"),
        Button("Back to Gear Results", "gear_results_page"),
        Button("Return Home", "index")])

# ROUTE 6: CALCULATE TARGET RPM

@route
def calculate_target_rpm(state: State, target_speed: float) -> Page:
    """Calculates engine RPM in every gear at the entered speed."""
    if len(state.setups) == 0:
        return Page(state, ["Please enter a vehicle setup first.",
            Button("Enter Vehicle Setup", "vehicle_setup_page")])
    if target_speed <= 0:
        state.message = "Target speed must be greater than zero."
        return Page(state, [state.message,
            Button("Try Again", "rpm_page")])
    setup = state.setups[state.active_setup_index]
    state.target_speed = target_speed
    state.results = calculate_rpm_results(setup, target_speed)
    state.message = ("RPM calculations completed at " + str(target_speed) + " MPH.")
    content = ["ENGINE RPM RESULTS",
               state.message,
               "",
               "Target Speed: " + str(state.target_speed) + " MPH",
               ""]
    for result in state.results:
        content.append("Gear " + str(result.gear_number) + ": " + str(round(result.engine_rpm, 2)) + " RPM")
        content.append("  " + result.warning)
        content.append("")

    content.extend([Button("Calculate Another Speed", "rpm_page"),
                    Button("Back to Gear Results", "gear_results_page"),
                    Button("Return Home", "index")])
    return Page(state, content)

# ROUTE 7: COMPARISON PAGE

@route
def comparison_page(state: State) -> Page:
    """Displays the form for entering a second gearing setup."""
    if len(state.setups) == 0:
        return Page(state, ["Please enter a vehicle setup first.",
            Button("Enter Vehicle Setup", "vehicle_setup_page")])
    setup = state.setups[state.active_setup_index]
    return Page(state, ["COMPARE GEARING CONFIGURATIONS",
                        "Enter a second final drive ratio and set of gear ratios.",
                        "The second setup will use the same tire diameter and "
                        "engine redline as your current setup.",
                        "",
                        "Current Final Drive Ratio: " + str(setup.final_drive),
                        "",
                        "Second Final Drive Ratio:",
                        TextBox("second_final_drive", 4.10),
                        "",
                        "Second Transmission Gear Ratios:",
                        TextBox("second_gear_ratios", "3.50, 2.20, 1.60, 1.20, 1.00, 0.85"),
                        "",
                Button("Compare Setups", "compare_setups"),
                Button("Back to Results", "gear_results_page"),
                Button("Return Home", "index")])

# ROUTE 8: COMPARE SETUPS

@route
def compare_setups(state: State, second_final_drive: float, second_gear_ratios: str) -> Page:
    """Calculates and compares two drivetrain configurations."""
    if len(state.setups) == 0:
        return Page(state, ["Please enter a vehicle setup first.",
            Button("Enter Vehicle Setup", "vehicle_setup_page")])
    original_setup = state.setups[state.active_setup_index]
    second_ratios = parse_gear_ratios(second_gear_ratios)
    second_setup = VehicleSetup(original_setup.tire_diameter,
                                original_setup.redline, second_final_drive, second_ratios)
    if not valid_setup(second_setup):
        state.message = "The second setup contains invalid values."
        return Page(state, [state.message,
            Button("Try Again", "comparison_page")])
    elif len(original_setup.gear_ratios) != len(second_ratios):
        state.message = "Both setups must have the same number of gears."
        return Page(state, [state.message,
            Button("Try Again", "comparison_page")])
    else:
        original_results = calculate_speed_results(original_setup)
        second_results = calculate_speed_results(second_setup)
        state.setups.append(second_setup)
        state.active_setup_index = len(state.setups) - 1
        state.results = second_results
        state.message = "Comparison completed successfully!"
        content = ["GEARING COMPARISON",
                   state.message,
                   "",
                   "Original Final Drive: " + str(original_setup.final_drive),
                   "Second Final Drive: " + str(second_setup.final_drive),
                   "",
                   "SPEED AT REDLINE",
                   ""]
        for i in range(len(original_results)):
            original_speed = original_results[i].speed_mph
            second_speed = second_results[i].speed_mph
            difference = second_speed - original_speed
            content.append("Gear " + str(i + 1))
            content.append("Original: " + str(round(original_speed, 2)) + " MPH")
            content.append("Second: " + str(round(second_speed, 2)) + " MPH")
            content.append("Difference: " + str(round(difference, 2)) + " MPH")
            if difference > 0:
                content.append("Second setup has a higher theoretical speed.")
            elif difference < 0:
                content.append("Original setup has a higher theoretical speed.")
            else:
                content.append("Both setups have the same theoretical speed.")
            content.append("")
        content.extend([Button("Compare Another Setup", "comparison_page"),
                        Button("View Second Setup Results", "gear_results_page"),
                        Button("Return Home", "index")])
        return Page(state, content)

# UNIT TESTS

test_setup = VehicleSetup(25.0, 7000.0, 3.73, [3.20, 2.10, 1.50, 1.20, 1.00, 0.80])
assert_equal(round(calculate_speed(7000, 25, 0.80, 3.73), 2), 174.47)
assert_equal(round(calculate_rpm(174.47, 25, 0.80, 3.73)), 7000)
assert_equal(parse_gear_ratios("3.20, 2.10, 1.50"), [3.20, 2.10, 1.50])
assert_equal(valid_setup(test_setup), True)

invalid_setup = VehicleSetup(0, 7000, 3.73, [3.20, 2.10])
assert_equal(valid_setup(invalid_setup), False)
assert_equal(len(calculate_speed_results(test_setup)), 6)
assert_equal(round(calculate_speed_results(test_setup)[0].speed_mph, 2), 43.62)

# WEBSITE INFORMATION AND SERVER

set_site_information("Reilly Ritenour",
                     "RaceGear is an automotive gearing calculator that "
                     "calculates vehicle speed and engine RPM using drivetrain "
                     "specifications.",
                     "Created using Python, Drafter, and the Bakery library. "
                     "Theoretical speed formula uses the standard 336.135 "
                     "conversion factor.",
                     "See the RaceGear planning document in the GitHub repository.", [])

start_server(State([], 0, 0.0, [], "Welcome to RaceGear!"),
             site_title="RaceGear - Automotive Calculator")

