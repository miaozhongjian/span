from convertdate import islamic, hebrew, persian, indian_civil
from lunarcalendar import Converter, Solar, Lunar, DateNotExist
from datetime import datetime, timedelta
import random
import json

_calendar_data = None
_festival_data = None
_question_template_data = None

def load_calendar_json():
    '''
        load calendar data from json file
    '''
    global _calendar_data
    with open("./resource/calendar.json", mode='r', encoding='utf-8') as reader:
        _calendar_data = json.loads(reader.read())

def load_question_template_json():
    '''
        load template data from json file
    '''
    global _question_template_data
    with open("./resource/question_template.json", mode='r', encoding='utf-8') as reader:
        _question_template_data = json.loads(reader.read())

def load_festival_json():
    '''
        load festival data from json file
    '''
    global _festival_data
    with open("./resource/festival.json", mode='r', encoding='utf-8') as reader:
        _festival_data = json.loads(reader.read())

load_festival_json()
load_calendar_json()
load_question_template_json()

def calendar_conversion(from_calendar: str, to_calendar: str, year:int, month: int, day: int, is_lunar_leap_month=False):
    '''calendar conversion'''

    assert from_calendar in ["gregorian", "islamic", "lunar", "hebrew", "shaka", "persian"]
    assert to_calendar in ["gregorian", "islamic", "lunar", "hebrew", "shaka",  "persian"]

    if from_calendar == to_calendar:
        return (year, month, day)

    # from gregorian calendar to another calendar
    if from_calendar == "gregorian":
        if to_calendar == "islamic":
            return islamic.from_gregorian(year=year, month=month, day=day)
        if to_calendar == "hebrew":
            return hebrew.from_gregorian(year=year, month=month, day=day)
        if to_calendar == "persian":
            return persian.from_gregorian(year=year,month=month, day=day)
        if to_calendar == "shaka":
            return indian_civil.from_gregorian(year=year, month=month, day=day)
        if to_calendar == "lunar":
            solar_date = Solar(year, month, day)
            lunar_date = Converter.Solar2Lunar(solar_date)
            if lunar_date.isleap:
                return (lunar_date.year, lunar_date.month, lunar_date.day, lunar_date.isleap)
            else:
                return (lunar_date.year, lunar_date.month, lunar_date.day)

    # from another calendar to gregorian calendar
    if to_calendar == "gregorian":
        if from_calendar == "islamic":
            return islamic.to_gregorian(year=year, month=month, day=day)
        if from_calendar == "hebrew":
            return hebrew.to_gregorian(year=year, month=month, day=day)
        if from_calendar == "persian":
            return persian.to_gregorian(year=year,month=month, day=day)
        if from_calendar == "shaka":
            return indian_civil.to_gregorian(year=year, month=month, day=day)
        if from_calendar == "lunar":
            try:
                lunar_date = Lunar(year, month, day, is_lunar_leap_month)
                solar_date = Converter.Lunar2Solar(lunar_date)
            except DateNotExist:
                lunar_date = Lunar(year, month, day, not is_lunar_leap_month)
                solar_date = Converter.Lunar2Solar(lunar_date)
            return (solar_date.year, solar_date.month, solar_date.day)

def get_current_date_in_calendar(calendar: str):
    '''get current date in a specified calendar system'''

    assert calendar in ["gregorian", "islamic", "lunar", "hebrew", "shaka", "persian"]

    gregorian_date = datetime.now()

    if calendar == "gregorian":
        return (gregorian_date.year, gregorian_date.month, gregorian_date.day)
    else:
        return calendar_conversion(
            from_calendar="gregorian",
            to_calendar=calendar,
            year=gregorian_date.year,
            month=gregorian_date.month,
            day=gregorian_date.day
        )

def search_calendar(calendar: str, year: int, month: int = None, day: int = None, festival: str = None, is_lunar_leap_month=False):
    '''An interface for cross-calendar date conversion'''

    if not ((month is not None and day is not None) or festival is not None):
        raise ValueError("You must provide either a complete date with `year`, `month`, and `day`, or a `year` and an `festival`.")

    if calendar not in ["gregorian", "islamic", "lunar", "hebrew", "shaka", "persian"]:
        raise ValueError(f"{calendar}, calendar must be one of ['gregorian', 'islamic', 'lunar', 'hebrew', 'shaka', 'persian'].")
    
    # mode1: search by year, month & day
    if year and month and day:

        gregorian_date_tuple = calendar_conversion(
            from_calendar=calendar, 
            to_calendar="gregorian", 
            year=year, 
            month=month, 
            day=day,
            is_lunar_leap_month=is_lunar_leap_month,
        )
        if not gregorian_date_tuple:
            raise ValueError(f"THIS DATE SEARCH IS NOT SUPPORT: {year}-{month}-{day}")

        key_of_gregorian_date_str = f"{gregorian_date_tuple[0]}-{gregorian_date_tuple[1]}-{gregorian_date_tuple[2]}"

        calendar = _calendar_data.get(key_of_gregorian_date_str, None)

        if not calendar:
            raise ValueError(f"THIS DATE SEARCH IS NOT SUPPORT: {key_of_gregorian_date_str}")
    
    # mode2: search by year & festival
    if year and festival:
        festival_month, festival_day = _festival_data[calendar][festival].split("-")
        gregorian_date_tuple = calendar_conversion(
            from_calendar=calendar, 
            to_calendar="gregorian", 
            year=year, 
            month=int(festival_month), 
            day=int(festival_day),
            is_lunar_leap_month=is_lunar_leap_month
        )

        key_of_gregorian_date_str = f"{gregorian_date_tuple[0]}-{gregorian_date_tuple[1]}-{gregorian_date_tuple[2]}"

        calendar = _calendar_data.get(key_of_gregorian_date_str, None)
    return calendar

def format_date_by_calendar(date_str: str, calendar: str, is_lunar_leap_month=False) -> str:
    '''format date string by calendar'''
    year, month, day = date_str.split("-")
    year, month, day = int(year), int(month), int(day)

    calendar_month_map = {
        "hebrew": {
            "1": "Nisan",
            "2": "Iyyar",
            "3": "Sivan",
            "4": "Tammuz",
            "5": "Av",
            "6": "Elul",
            "7": "Tishri",
            "8": "Heshvan",
            "9": "Kislev",
            "10": "Teveth",
            "11": "Shevat",
            "12": "Adar (Adar I)",
            "13": "Veadar  (Adar II)"
        },
        "shaka": {
            "1": "Chaitra",
            "2": "Vaishakha",
            "3": "Jyeshtha",
            "4": "Ashadha",
            "5": "Shravana",
            "6": "Bhadrapada",
            "7": "Ashwin",
            "8": "Kartika",
            "9": "Margashirsha",
            "10": "Pausha",
            "11": "Magha",
            "12": "Phalguna"
        },
        "islamic": {
            "1": "Muharram",
            "2": "Safar",
            "3": "Rabi' al-Awwal",
            "4": "Rabi' al-Thani (Rabi' al-Akhir)",
            "5": "Jumada al-Awwal",
            "6": "Jumada al-Thani (Jumada al-Akhir)",
            "7": "Rajab",
            "8": "Sha'ban",
            "9": "Ramadan",
            "10": "Shawwal",
            "11": "Dhu al-Qi'dah",
            "12": "Dhu al-Hijjah"
        },
        "persian": {
            "1": "Farvardin",
            "2": "Ordibehesht",
            "3": "Khordad",
            "4": "Tir",
            "5": "Mordad",
            "6": "Shahrivar",
            "7": "Mehr",
            "8": "Aban",
            "9": "Azar",
            "10": "Dey",
            "11": "Bahman",
            "12": "Esfand"
        }
    }

    if calendar.lower() in calendar_month_map:
        month = calendar_month_map[calendar.lower()][str(month)]
        return f"{day} {month} {year}"
    elif calendar.lower() == "lunar" or calendar.lower() == "chinese lunar":
        if is_lunar_leap_month:
            return date_str + " (lunar leap month)"
        
    return date_str

def format_template_as_query(template, template_slots):
    '''format template as query'''

    new_template_slots = {**template_slots}

    from_calendar = template_slots.get("from_calendar")
    to_calendar = template_slots.get("to_calendar")

    is_lunar_leap_month_str = template_slots.get("is_lunar_leap_month")
    system_date_str = template_slots.get("system_date_str")
    system_date_str = format_date_by_calendar(system_date_str, calendar=from_calendar, is_lunar_leap_month=bool(is_lunar_leap_month_str == "True"))
    new_template_slots["system_date_str"] = system_date_str

    if "expected_date_str" in template_slots:
        expected_date_str = template_slots.get("expected_date_str")
        expected_date_str = format_date_by_calendar(expected_date_str, calendar=to_calendar)
        new_template_slots["expected_date_str"] = expected_date_str

    # format calendar name
    if from_calendar == "lunar":
        from_calendar = "Chinese lunar"
    else:
        from_calendar = from_calendar.capitalize()

    if to_calendar == "lunar":
        to_calendar = "Chinese lunar"
    else:
        to_calendar = to_calendar.capitalize()

    new_template_slots["from_calendar"] = from_calendar
    new_template_slots["to_calendar"] = to_calendar

    return template.format(**new_template_slots)

def get_code_of_ground_truth(template_info: dict, template_slots: dict):
    '''get code of ground truth'''

    query_type = template_info.get("query_type")
    reasoning_type = template_info.get("reasoning_type")
    reasoning_content =  template_info.get("reasoning_content")
    reasoning_action = template_info.get("reasoning_action")

    from_calendar = template_slots.get("from_calendar").lower()
    to_calendar = template_slots.get("to_calendar").lower()
    n = template_slots.get("n")
    system_date_str = template_slots.get("system_date_str")
    expected_date_str = template_slots.get("expected_date_str")
    festival = template_slots.get("festival")
    is_lunar_leap_month = template_slots.get("is_lunar_leap_month")

    s_year, s_month, s_day = system_date_str.split("-")
    if expected_date_str:
        e_year, e_month, e_day = expected_date_str.split("-")

    # wh-question, date-based, from_calendar=gregorian
    if reasoning_type == "date-based" and query_type == "wh-question" and from_calendar == "gregorian":
        code_template = '''from datetime import datetime, timedelta

{from_calendar}_date_today = datetime({s_year},{s_month},{s_day})
{from_calendar}_date_{time_tag} = {from_calendar}_date_today{reasoning_action}

calendar = search_calendar(
    calendar="{from_calendar}", 
    year={from_calendar}_date_{time_tag}.year, 
    month={from_calendar}_date_{time_tag}.month, 
    day={from_calendar}_date_{time_tag}.day,
    is_lunar_leap_month = {is_lunar_leap_month}
)
answer = calendar.get("{to_calendar}_date")'''

    # yes/no question, date-based, from_calendar=gregorian
    if reasoning_type == "date-based" and query_type == "yes/no question" and from_calendar == "gregorian":
        code_template = '''from datetime import datetime, timedelta

{from_calendar}_date_today = datetime({s_year},{s_month},{s_day})
{from_calendar}_date_{time_tag} = {from_calendar}_date_today{reasoning_action}

calendar = search_calendar(
    calendar="{from_calendar}", 
    year={from_calendar}_date_{time_tag}.year, 
    month={from_calendar}_date_{time_tag}.month, 
    day={from_calendar}_date_{time_tag}.day,
    is_lunar_leap_month = {is_lunar_leap_month}
)
answer = bool(calendar.get("{to_calendar}_date") == "{e_year}-{e_month}-{e_day}")'''

    # wh-question, date-based, to_calendar=gregorian
    if reasoning_type == "date-based" and query_type == "wh-question" and from_calendar != "gregorian":
        code_template = '''from datetime import datetime, timedelta

{from_calendar}_date_today = "{s_year}-{s_month}-{s_day}"
calendar = search_calendar(
    calendar="{from_calendar}", 
    year={s_year}, 
    month={s_month}, 
    day={s_day},
    is_lunar_leap_month = {is_lunar_leap_month}
)
{to_calendar}_date_today = calendar.get("{to_calendar}_date")
{to_calendar}_date_today = datetime.strptime({to_calendar}_date_today, "%Y-%m-%d")

{to_calendar}_date_{time_tag} = {to_calendar}_date_today{reasoning_action}
answer = {to_calendar}_date_{time_tag}.strftime("%Y-%m-%d")'''

    # yes/no question, date-based, to_calendar=gregorian
    if reasoning_type == "date-based" and query_type == "yes/no question" and from_calendar != "gregorian":
        code_template = '''from datetime import datetime, timedelta

{from_calendar}_date_today = "{s_year}-{s_month}-{s_day}"
calendar = search_calendar(
    calendar="{from_calendar}", 
    year={s_year}, 
    month={s_month}, 
    day={s_day},
    is_lunar_leap_month = {is_lunar_leap_month}
)
{to_calendar}_date_today = calendar.get("{to_calendar}_date")
{to_calendar}_date_today = datetime.strptime({to_calendar}_date_today, "%Y-%m-%d")

{to_calendar}_date_{time_tag} = {to_calendar}_date_today{reasoning_action}
answer = bool(f"{{to_calendar}_date_{time_tag}.year}-{{to_calendar}_date_{time_tag}.month}-{{to_calendar}_date_{time_tag}.day}" == "{e_year}-{e_month}-{e_day}")'''

    # wh-question, festival-based
    if reasoning_type == "festival-based" and query_type == "wh-question":
        code_template = '''from datetime import datetime, timedelta

{from_calendar}_year = {s_year}{reasoning_action}

calendar = search_calendar(
    calendar="{from_calendar}", 
    year={from_calendar}_year, 
    festival="{festival}"
)
answer = calendar.get("{to_calendar}_date")'''
    
    # yes/no question, festival-based 
    if reasoning_type == "festival-based" and query_type == "yes/no question":
        code_template = '''from datetime import datetime, timedelta

{from_calendar}_year = {s_year}{reasoning_action}

calendar = search_calendar(
    calendar="{from_calendar}", 
    year={from_calendar}_year, 
    festival="{festival}"
)
answer = bool(calendar.get("{to_calendar}_date") == "{e_year}-{e_month}-{e_day}")'''

    time_tag = reasoning_content.replace(" ", "_").strip("\n ")

    # filling slots
    code = code_template.\
        replace("{reasoning_action}", reasoning_action).\
        replace("{time_tag}", time_tag).\
        replace("{s_year}", s_year).\
        replace("{s_month}", s_month).\
        replace("{s_day}", s_day).\
        replace("{n}", n).\
        replace("{from_calendar}", from_calendar).\
        replace("{to_calendar}", to_calendar).\
        replace("{is_lunar_leap_month}", is_lunar_leap_month)

    if festival:
        code = code.replace("{festival}", festival)

    if expected_date_str:
        code = code.\
            replace("{e_year}", e_year).\
            replace("{e_month}", e_month).\
            replace("{e_day}", e_day)

    return code

def get_expected_date_str(template: str, from_calendar: str, to_calendar: str, n: int, date: datetime=None, year_of_festival: int = None, festival: str = None):

    # date-based reasoning
    if "{festival}" not in template:
        if "{n} weeks ago" in template:
            expected_date = date - timedelta(days=n*7)
        elif "{n} weeks later" in template:
            expected_date =  date + timedelta(days=n*7)
        elif "{n} days ago" in template:
            expected_date = date - timedelta(days=n) 
        elif "{n} days later" in template:
            expected_date = date + timedelta(days=n)
        else:
            expected_date = date + timedelta(days=random.randint(-100, 100))
        
        expected_date = calendar_conversion(from_calendar = "gregorian", to_calendar = to_calendar, year=expected_date.year, month=expected_date.month, day=expected_date.day)
    
    # festival-based reasoning
    else:
        if "{n} years ago" in template:
            expected_year = year_of_festival - n
        elif "{n} years later" in template:
            expected_year = year_of_festival + n
        
        festival_month_day = _festival_data[from_calendar][festival]
        festival_month, festival_day = festival_month_day.split("-")

        expected_date = calendar_conversion(from_calendar = from_calendar, to_calendar = to_calendar, year=expected_year, month=int(festival_month), day=int(festival_day))

    expected_date_str = f"{expected_date[0]}-{expected_date[1]}-{expected_date[2]}"

    return expected_date_str

def load_span_benchmark(gregorian_system_date: datetime = datetime.now(), day_range_list: list =  [1,2,3,4,5], week_range_list: list =  [1,2,3,4,5], year_range_list: list =  [1,2,3,4,5], verbose=False, save_path = "./span_dataset_tmp.json"):
    '''load span benchmark'''

    n_day = 0
    n_week = 0
    n_year = 0

     # Define pairs of calendars for conversion
    calendar_tuple_list = [
        ("gregorian","islamic"), ("gregorian","lunar"), ("gregorian","hebrew"), ("gregorian","shaka"), ("gregorian","persian"),
        ("islamic","gregorian"), ("lunar","gregorian"), ("hebrew","gregorian"), ("shaka","gregorian"), ("persian","gregorian"),
    ]
    tmp = {}
    # Initialize empty dictionaries and lists for candidates and results
    candidates, res = {}, []

    for template_entry in _question_template_data:
        for (from_calendar, to_calendar) in calendar_tuple_list:
            # Convert the system date from the Gregorian calendar to the current 'from_calendar'
            system_time = calendar_conversion(
                from_calendar="gregorian", 
                to_calendar=from_calendar,
                year=gregorian_system_date.year, 
                month=gregorian_system_date.month, 
                day=gregorian_system_date.day
            )
            is_lunar_leap_month = "True" if len(system_time) == 4 else "False"
            system_time_str = f"{system_time[0]}-{system_time[1]}-{system_time[2]}"
            template, template_info = (template_entry[key] for key in ("template", "template_info"))
            reasoning_type = template_info.get("reasoning_type")
            reasoning_content = template_info.get("reasoning_content")
            reasoning_action = template_info.get("reasoning_action")

            # instantiate date-based templates
            if reasoning_type == "date-based":
                
                range_list = day_range_list if "days" in reasoning_content else week_range_list
                for n in range_list:
                    expected_date_str = get_expected_date_str(
                        template=template,
                        from_calendar=from_calendar,
                        to_calendar=to_calendar,
                        date=gregorian_system_date,
                        n = n
                    )
                    template_slots = {
                        "from_calendar": from_calendar,
                        "to_calendar": to_calendar,
                        "system_date_str": system_time_str,
                        "expected_date_str": expected_date_str,
                        "n": str(n),
                        "is_lunar_leap_month": is_lunar_leap_month
                    }
                    query = format_template_as_query(template, template_slots)
                    candidates[query] = {
                        "template_info": template_info, 
                        "template_slots": template_slots
                    }
                    if "days" in reasoning_content:
                        n_day += 1
                    else:
                        n_week += 1
            
            # instantiate festival-based templates
            if reasoning_type == "festival-based":
                if from_calendar in ["shaka", "hebrew"]:
                    continue
                for festival in _festival_data[from_calendar]:
                    for n in year_range_list:
                        expected_date_str = get_expected_date_str(
                                        template=template,
                                        from_calendar=from_calendar,
                                        to_calendar=to_calendar,
                                        date=gregorian_system_date,
                                        n = n,
                                        festival=festival,
                                        year_of_festival=system_time[0],
                                    )
                        template_slots = {
                            "from_calendar": from_calendar,
                            "to_calendar": to_calendar,
                            "system_date_str": system_time_str,
                            "expected_date_str": expected_date_str,
                            "n": str(n),
                            "festival": festival,
                            "is_lunar_leap_month": is_lunar_leap_month
                        }
                        query = format_template_as_query(template, template_slots)
                        candidates[query] = {
                            "template_info": template_info, 
                            "template_slots": template_slots
                        }
                        n_year += 1


    with open(save_path, mode='w', encoding='utf-8') as writer:
        for index, query in enumerate(candidates):
            template_info, template_slots = (candidates[query][key] for key in ("template_info", "template_slots"))
            
            # Get executable code for the label
            label_code = get_code_of_ground_truth(template_info, template_slots)

            local_namespace = {}
            # Execute the label code within the current global and local context
            exec(label_code, globals(), local_namespace)

            answer = local_namespace.get("answer")

            if not isinstance(answer, bool):
                answer = format_date_by_calendar(answer, calendar=template_slots.get("to_calendar"))

            entry ={
                "index": index,
                "system_content": query.split(". ")[0] + ".",
                "user_content": query.split(". ")[1],
                "answer": answer,
                "template_info": template_info,
                "template_slots": template_slots,
                "system_date": gregorian_system_date.strftime("%Y-%m-%d")
            }

            writer.write(json.dumps(entry, ensure_ascii=False) + "\n")
            writer.flush()
            res.append(entry)

    return res

if __name__ == '__main__':

    date = datetime(2025,7,1)
    n_d = [1,2,3,4,5,6,7,8,9,10]
    n_w = [1,2,3,4,5,6,7,8,9,10]
    n_y = [1,2,3,4,5]
    dataset = load_span_benchmark(
        gregorian_system_date=date,
        day_range_list=n_d,
        week_range_list=n_w,
        year_range_list=n_y
    )
    print(len(dataset))