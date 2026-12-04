from dataclasses import dataclass
import math
from drafter import *

set_website_title("construction-manager-site")
set_site_information(
    author="Mason Pust",
    description="Manage construction projects.",
    sources="Thanks to the Drafter docs and my study group.",
    planning=["CS1-0.pdf", "CS1-1.pdf", "CLAUDECONVO.pdf", "CHATCONVO.pdf", "CLAUDECONVO2.pdf", "CS1-3.pdf", "CS1-4.pdf],
    links=["https://github.com/mhpust-cyber/construction-manager-site/blob/main/CS1-0.pdf", "https://github.com/mhpust-cyber/construction-manager-site/blob/main/CS1-1.pdf"
          , "https://github.com/mhpust-cyber/construction-manager-site/blob/main/CLAUDECONVO.pdf", "https://github.com/mhpust-cyber/construction-manager-site/blob/main/CHATCONVO.pdf", 
           "https://github.com/mhpust-cyber/construction-manager-site/blob/main/CLAUDECONVO2.pdf", 
          "https://github.com/mhpust-cyber/construction-manager-site/blob/main/CS1-3.pdf", 
           "https://github.com/mhpust-cyber/construction-manager-site/blob/main/CS1-4.pdf"],
)
hide_debug_information()
set_website_framed(False)


add_website_css("body", "background-color: #e6e6e6; color: #2b2b2b; font-family: 'Trebuchet MS', Arial, sans-serif; max-width: 850px; margin: 0 auto; padding: 20px;")
add_website_css("h1", "background-color: #2b2b2b; color: #FFC20E; padding: 15px; text-transform: uppercase; letter-spacing: 2px; border-bottom: 10px solid; border-image: repeating-linear-gradient(45deg, #FFC20E, #FFC20E 10px, #2b2b2b 10px, #2b2b2b 20px) 10;")
add_website_css("h2", "border-left: 8px solid #FFC20E; padding-left: 10px;")
add_website_css("button, input[type=submit]", "background-color: #FFC20E; color: #2b2b2b; border: 2px solid #2b2b2b; font-weight: bold; text-transform: uppercase; padding: 8px 14px; margin: 4px; cursor: pointer;")
add_website_css("button:hover, input[type=submit]:hover", "background-color: #2b2b2b; color: #FFC20E;")
add_website_css("input, textarea, select", "border: 2px solid #2b2b2b; padding: 6px; margin: 4px 0;")
add_website_css("hr", "border: 0; border-top: 3px dashed #999999;")

# ---------------------------------
# DATA CLASSES
# ---------------------------------

@dataclass
class Project:
    """A construction project.

    ADVANCED TECHNIQUE NOTE: Progress is NOT stored here. It is always
    calculated from the project's tasks by calculate_progress(), so the
    number can never get out of sync with the task list.
    """
    name: str
    location: str
    description: str
    budget: float


@dataclass
class Task:
    """A task that belongs to one project (linked by project name)."""
    name: str
    project_name: str
    description: str
    status: str


@dataclass
class Material:
    """A material purchase for one project (linked by project name)."""
    name: str
    project_name: str
    amount: float
    unit: str
    price: float


@dataclass
class State:
    """The website's saved data.

    ADVANCED TECHNIQUE NOTE: The type hints list[Project], list[Task], and
    list[Material] say what kind of object each list holds.

    Fields:
        projects, tasks, materials: lists of dataclass instances
        selected_project: name of the project the user last viewed or added
            to. It is used as the default choice in the "Add" forms.
        message: feedback (success or error) shown on the next page
    """
    projects: list[Project]
    tasks: list[Task]
    materials: list[Material]
    selected_project: str
    message: str


# ---------------------------------
# CONSTANTS
# ---------------------------------

TASK_STATUSES = [
    "Not Started",
    "In Progress",
    "Completed"
]

MATERIAL_UNITS = [
    "pounds",
    "tons",
    "ounces",
    "grams",
    "kilograms",
    "pieces",
    "feet",
    "inches",
    "yards",
    "meters",
    "square feet",
    "square yards",
    "cubic feet",
    "cubic yards",
    "gallons",
    "liters",
    "bags",
    "boxes",
    "loads"
]


# ---------------------------------
# HELPER FUNCTIONS
# ---------------------------------

def parse_number(text: str) -> "float | None":
    """Convert text typed by the user into a number, or return None.

    ADVANCED TECHNIQUES USED HERE:

    1. try/except: Python tries to run float(text). If the user typed
       something that is not a number (like "abc" or an empty box), float()
       raises a ValueError. The except block catches that error so the
       program does not crash, and we return None instead.

    2. The return type hint "float | None" means "this function returns
       either a float or None". It is written in quotes so Python treats
       it as plain text and does not evaluate it when the function is
       defined. This avoids errors on Python versions that do not support
       the | symbol in type hints.

    3. math.isfinite(): float() accepts the strings "nan" and "inf", which
       are not real prices or quantities. isfinite() returns False for them,
       so we reject them too.
    """
    try:
        value = float(text)
    except ValueError:
        return None

    if not math.isfinite(value):
        return None

    return value


def format_money(value: float) -> str:
    """Return a number as a money string such as "$1,234.50".

    ADVANCED TECHNIQUE: f-string format specifier. Inside an f-string,
    {value:,.2f} means: format value as a float (f) with 2 digits after
    the decimal point (.2) and commas as thousands separators (,).
    This avoids ugly floating point output like $30.299999999999997.
    """
    return f"${value:,.2f}"


def take_message(state: State) -> str:
    """Return the current message and clear it so it only shows once.

    Each page calls this when it is built, so an error or success message
    appears on the page the user actually sees, and does not stay around
    afterward.
    """
    message = state.message
    state.message = ""
    return message


def find_project(state: State, project_name: str) -> "Project | None":
    """Return the Project with the given name, or None if it does not exist.

    ADVANCED TECHNIQUE: "Project | None" in the return type hint means
    the function returns either a Project or None. It is written in quotes
    so Python treats it as plain text and does not evaluate it when the
    function is defined, which avoids errors on Python versions that do
    not support the | symbol in type hints.
    """
    for project in state.projects:
        if project.name == project_name:
            return project

    return None


def calculate_progress(state: State, project_name: str) -> float:
    """Return the percentage (0 to 100) of a project's tasks that are Completed."""
    total_tasks = 0
    completed_tasks = 0

    for task in state.tasks:
        if task.project_name == project_name:
            total_tasks += 1

            if task.status == "Completed":
                completed_tasks += 1

    if total_tasks == 0:
        return 0.0

    return completed_tasks / total_tasks * 100


def calculate_material_cost(state: State, project_name: str) -> float:
    """Return the total cost (amount * price) of all materials for a project."""
    total_cost = 0.0

    for material in state.materials:
        if material.project_name == project_name:
            total_cost += material.amount * material.price

    return total_cost


def default_project_choice(state: State, project_options: list[str]) -> str:
    """Pick which project should be pre-selected in an "Add" form.

    ADVANCED TECHNIQUE: The type hint list[str] means project_options is
    a list that contains strings (the project names).

    Uses the project the user last viewed (state.selected_project) if it
    still exists; otherwise falls back to the first project.
    """
    if state.selected_project in project_options:
        return state.selected_project

    return project_options[0]


# ---------------------------------
# HOME PAGE
# ---------------------------------

@route
def index(state: State) -> Page:
    return home(state)


@route
def home(state: State) -> Page:
    return Page(state, [
        Header("Construction Project Manager"),
        take_message(state),
        "Organize construction projects, track progress, and manage material costs.",

        Header("Main Menu", 2),

        Button("Projects", "projects"),
        Button("Tasks", "tasks"),
        Button("Materials", "materials"),
        Button("Budget Summary", "budget_summary")
    ])


# ---------------------------------
# PROJECT ROUTES
# ---------------------------------

@route
def projects(state: State) -> Page:
    content = [
        Header("Construction Projects"),
        take_message(state),
        Button("Add a Project", "add_project"),
        HorizontalRule()
    ]

    if len(state.projects) == 0:
        content.append("No projects have been added yet.")

    for project in state.projects:
        progress = calculate_progress(state, project.name)

        # Div groups several components into one styled box (a "card").
        content.append(Div(
            Header(project.name, 2),
            "Location: " + project.location,
            "Budget: " + format_money(project.budget),
            "Completion: " + str(round(progress, 1)) + "%",
            Button(
                "View Project Details",
                "project_details",
                [Argument("project_name", project.name)]
            ),
            style_background_color="white",
            style_border_left="8px solid #FFC20E",
            style_padding="12px",
            style_margin_bottom="15px"
        ))

    content.append(Button("Home", "home"))

    return Page(state, content)


@route
def add_project(state: State) -> Page:
    return Page(state, [
        Header("Add a New Project"),
        take_message(state),

        "Project Name:",
        LineBreak(),
        TextBox("project_name", ""),
        LineBreak(),

        "Project Location:",
        LineBreak(),
        TextBox("project_location", ""),
        LineBreak(),

        "Project Description:",
        LineBreak(),
        TextArea("project_description", ""),
        LineBreak(),

        "Project Budget:",
        LineBreak(),
        TextBox("project_budget", "0"),
        LineBreak(),

        Button("Save Project", "save_project"),
        Button("Cancel", "projects")
    ])


@route
def save_project(
    state: State,
    project_name: str,
    project_location: str,
    project_description: str,
    project_budget: str
) -> Page:
    # project_budget arrives as text from the TextBox, so we convert it
    # ourselves with parse_number() (which uses try/except).
    budget = parse_number(project_budget)

    if project_name.strip() == "":
        state.message = "Please enter a project name."
        return add_project(state)

    if find_project(state, project_name.strip()) is not None:
        state.message = "A project with that name already exists."
        return add_project(state)

    if project_location.strip() == "":
        state.message = "Please enter a project location."
        return add_project(state)

    if budget is None:
        state.message = "The project budget must be a number."
        return add_project(state)

    if budget < 0:
        state.message = "The project budget cannot be negative."
        return add_project(state)

    new_project = Project(
        project_name.strip(),
        project_location.strip(),
        project_description,
        budget
    )

    state.projects.append(new_project)
    state.selected_project = new_project.name
    state.message = "Project successfully added!"

    return projects(state)


@route
def project_details(state: State, project_name: str) -> Page:
    found_project = find_project(state, project_name)

    if found_project is None:
        return Page(state, [
            Header("Project Not Found"),
            Button("View Projects", "projects"),
            Button("Home", "home")
        ])

    # Remember which project the user is looking at so the "Add a Task"
    # and "Add Materials" forms can pre-select it.
    state.selected_project = project_name

    progress = calculate_progress(state, project_name)
    material_cost = calculate_material_cost(state, project_name)
    budget_remaining = found_project.budget - material_cost

    content = [
        Header("Project Details"),
        take_message(state),
        Header(found_project.name, 2),
        "Location: " + found_project.location,
        "Description: " + found_project.description,
        "Project Budget: " + format_money(found_project.budget),
        "Completion: " + str(round(progress, 1)) + "%",
        "Material Costs: " + format_money(material_cost),
        "Budget Remaining: " + format_money(budget_remaining),
        HorizontalRule(),
        Header("Project Tasks", 2)
    ]

    found_task = False

    for task in state.tasks:
        if task.project_name == project_name:
            found_task = True
            content.append(task.name + " - " + task.status)

    if not found_task:
        content.append("No tasks have been added to this project.")

    content.append(HorizontalRule())
    content.append(Button("Add a Task", "add_task"))
    content.append(Button("Add Materials", "add_material"))
    content.append(Button("View Projects", "projects"))
    content.append(Button("Home", "home"))

    return Page(state, content)


# ---------------------------------
# TASK ROUTES
# ---------------------------------

@route
def tasks(state: State) -> Page:
    content = [
        Header("Project Tasks"),
        take_message(state),
        Button("Add a Task", "add_task"),
        HorizontalRule()
    ]

    if len(state.tasks) == 0:
        content.append("No tasks have been added yet.")

    for task_number in range(len(state.tasks)):
        task = state.tasks[task_number]

        content.append(Header(task.name, 2))
        content.append("Project: " + task.project_name)
        content.append("Description: " + task.description)
        content.append("Status: " + task.status)

        content.append("Change Status:")

        for status in TASK_STATUSES:
            content.append(
                Button(
                    status,
                    "update_task_status",
                    [
                        Argument("task_number", task_number),
                        Argument("new_status", status)
                    ]
                )
            )

        content.append(HorizontalRule())

    content.append(Button("Home", "home"))

    return Page(state, content)


@route
def add_task(state: State) -> Page:
    project_options = []

    for project in state.projects:
        project_options.append(project.name)

    if len(project_options) == 0:
        return Page(state, [
            Header("Add a Task"),
            "You must create a project first.",
            Button("Add a Project", "add_project"),
            Button("Home", "home")
        ])

    return Page(state, [
        Header("Add a New Task"),
        take_message(state),

        "Task Name:",
        LineBreak(),
        TextBox("task_name", ""),
        LineBreak(),

        "Choose a Project:",
        LineBreak(),
        SelectBox(
            "project_name",
            project_options,
            default_project_choice(state, project_options)
        ),
        LineBreak(),

        "Task Description:",
        LineBreak(),
        TextArea("task_description", ""),
        LineBreak(),

        "Task Status:",
        LineBreak(),
        SelectBox("task_status", TASK_STATUSES, "Not Started"),
        LineBreak(),

        Button("Save Task", "save_task"),
        Button("Cancel", "tasks")
    ])


@route
def save_task(
    state: State,
    task_name: str,
    project_name: str,
    task_description: str,
    task_status: str
) -> Page:

    if task_name.strip() == "":
        state.message = "Please enter a task name."
        return add_task(state)

    if task_status not in TASK_STATUSES:
        state.message = "Please select a valid task status."
        return add_task(state)

    new_task = Task(
        task_name.strip(),
        project_name,
        task_description,
        task_status
    )

    state.tasks.append(new_task)
    state.selected_project = project_name
    state.message = "Task successfully added!"

    return tasks(state)


@route
def update_task_status(
    state: State,
    task_number: int,
    new_status: str
) -> Page:

    if task_number < 0 or task_number >= len(state.tasks):
        state.message = "That task could not be found."
        return tasks(state)

    if new_status not in TASK_STATUSES:
        state.message = "Please select a valid status."
        return tasks(state)

    state.tasks[task_number].status = new_status
    state.message = "Task status successfully updated!"

    return tasks(state)


# ---------------------------------
# MATERIAL ROUTES
# ---------------------------------

@route
def materials(state: State) -> Page:
    content = [
        Header("Construction Materials"),
        take_message(state),
        Button("Add a Material", "add_material"),
        HorizontalRule()
    ]

    if len(state.materials) == 0:
        content.append("No materials have been added yet.")

    # Loop by position (index) so each Remove button knows which material
    # in the list it should delete.
    for material_number in range(len(state.materials)):
        material = state.materials[material_number]
        total_cost = material.amount * material.price

        content.append(Header(material.name, 2))
        content.append("Project: " + material.project_name)
        content.append(
            "Quantity: " + str(material.amount) + " " + material.unit
        )
        content.append("Price Per Unit: " + format_money(material.price))
        content.append("Total Cost: " + format_money(total_cost))
        content.append(
            Button(
                "Remove Material",
                "remove_material",
                [Argument("material_number", material_number)]
            )
        )
        content.append(HorizontalRule())

    content.append(Button("Home", "home"))

    return Page(state, content)


@route
def add_material(state: State) -> Page:
    project_options = []

    for project in state.projects:
        project_options.append(project.name)

    if len(project_options) == 0:
        return Page(state, [
            Header("Add a Material"),
            "You must create a project first.",
            Button("Add a Project", "add_project"),
            Button("Home", "home")
        ])

    return Page(state, [
        Header("Add a New Material"),
        take_message(state),

        "Material Name:",
        LineBreak(),
        TextBox("material_name", ""),
        LineBreak(),

        "Choose a Project:",
        LineBreak(),
        SelectBox(
            "project_name",
            project_options,
            default_project_choice(state, project_options)
        ),
        LineBreak(),

        "Quantity (numbers only):",
        LineBreak(),
        TextBox("amount", "1"),
        LineBreak(),

        "Select Material Unit:",
        LineBreak(),
        SelectBox("unit", MATERIAL_UNITS, "pounds"),
        LineBreak(),

        "Price Per Unit:",
        LineBreak(),
        TextBox("price", "0"),
        LineBreak(),

        Button("Save Material", "save_material"),
        Button("Cancel", "materials")
    ])


@route
def save_material(
    state: State,
    material_name: str,
    project_name: str,
    amount: str,
    unit: str,
    price: str
) -> Page:
    # amount and price arrive as text from TextBoxes, so we convert them
    # ourselves with parse_number() (which uses try/except).
    amount_number = parse_number(amount)
    price_number = parse_number(price)

    if material_name.strip() == "":
        state.message = "Please enter a material name."
        return add_material(state)

    if amount_number is None:
        state.message = "Quantity must be a number."
        return add_material(state)

    if amount_number <= 0:
        state.message = "Quantity must be greater than zero."
        return add_material(state)

    if price_number is None:
        state.message = "Price must be a number."
        return add_material(state)

    if price_number < 0:
        state.message = "Price cannot be negative."
        return add_material(state)

    if unit not in MATERIAL_UNITS:
        state.message = "Please select a valid material unit."
        return add_material(state)

    new_material = Material(
        material_name.strip(),
        project_name,
        amount_number,
        unit,
        price_number
    )

    state.materials.append(new_material)
    state.selected_project = project_name
    state.message = "Material successfully added!"

    return materials(state)


@route
def remove_material(state: State, material_number: int) -> Page:
    """Delete one material from the list and return to the Materials page.

    ADVANCED TECHNIQUE: list.pop(index) removes the item at that position
    in the list AND returns it. We keep the returned Material in
    "removed" so we can show its name in the confirmation message.
    The range check first makes sure the position exists, because pop()
    crashes with an IndexError if the position is out of range.
    """
    if material_number < 0 or material_number >= len(state.materials):
        state.message = "That material could not be found."
        return materials(state)

    removed = state.materials.pop(material_number)
    state.message = removed.name + " was removed."

    return materials(state)


# ---------------------------------
# BUDGET SUMMARY
# ---------------------------------

@route
def budget_summary(state: State) -> Page:
    content = [
        Header("Project Budget Summary"),
        take_message(state)
    ]

    if len(state.projects) == 0:
        content.append("Create a project to view its budget summary.")

    for project in state.projects:
        material_cost = calculate_material_cost(state, project.name)
        remaining_budget = project.budget - material_cost

        content.append(HorizontalRule())
        content.append(Header(project.name, 2))

        # LineBreak() puts each piece of information on its own line.
        content.append("Location: " + project.location)
        content.append(LineBreak())
        content.append("Original Budget: " + format_money(project.budget))
        content.append(LineBreak())
        content.append("Material Costs: " + format_money(material_cost))
        content.append(LineBreak())
        content.append("Remaining Budget: " + format_money(remaining_budget))
        content.append(LineBreak())

        if remaining_budget < 0:
            content.append(Div(
                "WARNING: This project is over budget!",
                style_color="#c0392b",
                style_font_weight="bold"
            ))
        else:
            content.append("This project is within its material budget.")
            content.append(LineBreak())

    content.append(HorizontalRule())
    content.append(Button("Home", "home"))

    return Page(state, content)


# ---------------------------------
# START THE WEBSITE
# ---------------------------------

start_server(
    State(
        [],
        [],
        [],
        "",
        "Welcome to your Construction Project Manager!"
    )
)

