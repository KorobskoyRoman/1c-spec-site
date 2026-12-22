# -*- coding: utf-8 -*-
"""Собирает читаемые страницы docs/ из notes/. В начало кладёт короткий пересказ задачи."""
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from task_briefs import brief_for

ROOT = Path(__file__).resolve().parents[1]
NOTES = ROOT / "notes"
DOCS = ROOT / "docs"

SECTIONS = [
    ("operativnyy-uchet.md", "ou", "Оперативный учёт", "operativnyy-uchet"),
    ("buhgalterskiy-uchet.md", "bu", "Бухгалтерский учёт", "buhgalterskiy-uchet"),
    ("raschety.md", "calc", "Периодические расчёты", "slozhnye-raschety"),
    ("biznes-processy.md", "bp", "Бизнес-процессы", "biznes-processy"),
    ("upravlyaemye-formy.md", "uf", "Управляемые формы", "upravlyaemye-formy"),
]
BY_FILE = {a: (b, c, d) for a, b, c, d in SECTIONS}

CODE_HEADING = {
    "ou": "Проведение и контроль остатков",
    "bu": "Проведение и контроль остатков",
    "calc": "Расчёт",
    "bp": "Маршрут и модули",
    "uf": "Формы и модули",
}

TYPE_LEAD = {
    "ou": "Регистры накопления: остатки, партии, резервы, себестоимость и контроль при проведении.",
    "bu": "План счетов, регистр бухгалтерии, проводки и отчёты по остаткам и оборотам.",
    "calc": "Планы видов расчёта, регистры расчёта, период действия, база и вытеснение.",
    "bp": "Карты маршрута, точки бизнес-процесса, задачи и адресация.",
    "uf": "Формы, команды, динамические списки и программное создание элементов.",
}

EXTRAS = [
    ("ou-01", "ou", "Трансфертные цены", "operativnyy-uchet.md"),
    ("ou-02", "ou", "Комитенты", "operativnyy-uchet.md"),
    ("bu-01", "bu", "Кролики", "buhgalterskiy-uchet.md"),
    ("bu-02", "bu", "Возврат товара", "buhgalterskiy-uchet.md"),
    ("bu-03", "bu", "Сроки годности", "buhgalterskiy-uchet.md"),
    ("spr-01", "calc", "Учёт рабочего времени", "raschety.md"),
    ("uf-01", "uf", "Форма физического лица", "upravlyaemye-formy.md"),
]

MARKERS = [
    "РегистрНакопления",
    "РегистрСведений",
    "РегистрБухгалтерии",
    "РегистрРасчета",
    "Регистр накопления",
    "Регистр сведений",
    "Регистр бухгалтерии",
    "Регистр расчета",
    "Регистр расчёта",
    "Документ «",
    "Справочник ",
    "План видов",
    "План счетов",
    "Задача ",
    "БизнесПроцесс",
    "Бизнес-процесс",
    "Роль:",
    "Параметр сеанса",
    "Параметры сеанса",
    "Параметр Сеанса",
    "Виды расчета",
    "ПВР ",
    "Документ ",
    "Общий модуль ",
    "Отчет ",
    "Отчёт ",
    "ТабЧасть",
    "Регистраторы:",
    "Тип.",
    "Роли:",
    "Регламентные задания",
    "ОбщийМодуль ",
    "МодульПриложения ",
    "Модуль сеанса:",
    "Задачи:",
    "Создан документ ",
    "Создан справочник ",
    "ПланСчетов:",
    "Виды Субконто:",
    "Настраиваем ",
    "В документе ",
    "В случае ",
    "В системе ",
    "Для получения ",
    "Для хранения ",
    "Для организации ",
    "Для учета ",
    "При расчете ",
    "Себестоимость ",
    "Добавлен признак",
    "Добавлен также",
    "Использует период",
    "НЕ использует",
    "Не Использует",
    "Не использует",
    "Зависит по",
    "Зависит от",
    "Не зависит",
    "Поскольку ",
    "Получение списка",
]
TYPE_REFS = (
    ("ChartOfCharacteristicTypesRef.", "ПланВидовХарактеристикСсылка."),
    ("ChartOfCalculationTypesRef.", "ПланВидовРасчетаСсылка."),
    ("ChartOfAccountsRef.", "ПланСчетовСсылка."),
    ("CatalogRef.", "СправочникСсылка."),
    ("DocumentRef.", "ДокументСсылка."),
    ("EnumRef.", "ПеречислениеСсылка."),
    ("InformationRegister.", "РегистрСведений."),
    ("AccumulationRegister.", "РегистрНакопления."),
    ("AccountingRegister.", "РегистрБухгалтерии."),
    ("CalculationRegister.", "РегистрРасчета."),
    ("ChartOfCharacteristicTypes.", "ПланВидовХарактеристик."),
    ("DataProcessor.", "Обработка."),
    ("SessionParameter.", "ПараметрСеанса."),
    ("Subsystem.", "Подсистема."),
    ("Document.", "Документ."),
    (".Resource.", ".Ресурс."),
    (".Attribute.", ".Реквизит."),
    ("Role.", "Роль."),
)
HEAD_CLASS = {
    "ChartOfCharacteristicTypes": "План видов характеристик",
    "DataProcessor": "Обработка",
    "SessionParameter": "Параметр сеанса",
    "Role": "Роль",
}
WORDS = (
    ("RecorderSubordinate", "Подчинение регистратору"),
    ("Nonperiodical", "Непериодический"),
    ("Independent", "Независимый"),
    ("Quarter", "В пределах квартала"),
    ("Second", "В пределах секунды"),
    ("Month", "В пределах месяца"),
    ("Year", "В пределах года"),
    ("Day", "В пределах дня"),
    ("Deny", "запрещено"),
    ("Allow", "разрешено"),
)
KIND_RU = {
    "Catalogs": "Справочники",
    "Documents": "Документы",
    "Enums": "Перечисления",
    "Reports": "Отчёты",
    "DataProcessors": "Обработки",
    "InformationRegisters": "Регистры сведений",
    "AccumulationRegisters": "Регистры накопления",
    "AccountingRegisters": "Регистры бухгалтерии",
    "CalculationRegisters": "Регистры расчёта",
    "ChartsOfAccounts": "Планы счетов",
    "ChartsOfCharacteristicTypes": "Планы видов характеристик",
    "ChartsOfCalculationTypes": "Планы видов расчёта",
    "BusinessProcesses": "Бизнес-процессы",
    "Tasks": "Задачи",
    "CommonModules": "Общие модули",
    "Constants": "Константы",
    "CommonForms": "Общие формы",
    "ExchangePlans": "Планы обмена",
    "DocumentJournals": "Журналы документов",
    "Sequences": "Последовательности",
    "FilterCriteria": "Критерии отбора",
    "SettingsStorages": "Хранилища настроек",
    "ScheduledJobs": "Регламентные задания",
    "EventSubscriptions": "Подписки на события",
    "FunctionalOptions": "Функциональные опции",
    "FunctionalOptionsParameters": "Параметры функциональных опций",
    "DefinedTypes": "Определяемые типы",
    "SessionParameters": "Параметры сеанса",
    "Roles": "Роли",
    "Subsystems": "Подсистемы",
    "CommonPictures": "Общие картинки",
    "CommonTemplates": "Общие макеты",
    "CommonCommands": "Общие команды",
    "CommandGroups": "Группы команд",
    "WebServices": "Web-сервисы",
    "HTTPServices": "HTTP-сервисы",
    "WSReferences": "WS-ссылки",
    "XDTOPackages": "Пакеты XDTO",
    "StyleItems": "Элементы стиля",
    "Languages": "Языки",
    "Interfaces": "Интерфейсы",
}
MODULE_FILE = {
    "ObjectModule.bsl": "МодульОбъекта",
    "ManagerModule.bsl": "МодульМенеджера",
    "RecordSetModule.bsl": "МодульНабораЗаписей",
    "CommandModule.bsl": "МодульКоманды",
    "ValueManagerModule.bsl": "МодульМенеджераЗначения",
    "SessionModule.bsl": "МодульСеанса",
    "ManagedApplicationModule.bsl": "МодульУправляемогоПриложения",
    "OrdinaryApplicationModule.bsl": "МодульОбычногоПриложения",
    "ExternalConnectionModule.bsl": "МодульВнешнегоСоединения",
}

FIELD_MARKS = (
    "Измерение:",
    "Измерения:",
    "Ресурс:",
    "Ресурсы:",
    "Реквизиты:",
    "Тип регистра:",
    "Периодичность:",
    "Режим записи:",
    "Адресация:",
    "Формы:",
    "Виды расчета:",
    "Реквизиты адресации:",
    "РеквизитыАдресации:",
    "Основной реквизит адресации:",
    "ТекущийИсполнитель:",
    "Текущий исполнитель:",
)


KIND_PREFIX = (
    ("РегистрБухгалтерии.", "Регистр бухгалтерии."),
    ("РегистрНакопления.", "Регистр накопления."),
    ("РегистрСведений.", "Регистр сведений."),
    ("РегистрРасчета.", "Регистр расчёта."),
    ("РегистрБухгалтерии", "Регистр бухгалтерии"),
    ("РегистрНакопления", "Регистр накопления"),
    ("РегистрСведений", "Регистр сведений"),
    ("РегистрРасчета", "Регистр расчёта"),
    ("Регистр Накопления", "Регистр накопления"),
    ("Регистр Сведений", "Регистр сведений"),
    ("Регистр сведений", "Регистр сведений"),
    ("ПланСчетов", "План счетов"),
    ("ДокументРасходная", "Документ Расходная"),
    ("ДокументПриходная", "Документ Приходная"),
    ("БизнесПроцесс ", "Бизнес-процесс "),
    ("БизнесПроцессы:", "Бизнес-процессы:"),
    ("Виды Субконто", "Виды субконто"),
)

HOW_FIELD = re.compile(
    r"^(Измерения|Измерение|Ресурсы|Ресурс|РеквизитыАдресации|Реквизиты адресации|"
    r"Реквизиты|Реквизит|Тип регистра|Периодичность|Режим записи|Регистраторы|"
    r"Перерасчеты|Перерасчёт|Адресация|Формы|Виды расчета|Виды субконто|План счетов|"
    r"Методика проведения|Основной реквизит адресации|ТекущийИсполнитель|"
    r"Текущий исполнитель|ТабЧасть|Таб\.часть|Владелец|Вид регистра|Тип\b|Вид\b)\s*:?\s*(.*)$",
    re.I,
)
HOW_OBJECT = re.compile(
    r"^(Регистр (?:бухгалтерии|накопления|сведений|расчёта|расчета)|"
    r"Документ|Справочник|План счетов|План видов|ПВР|Задача|Бизнес-процесс|"
    r"Отчет|Отчёт|Общий модуль|Перечисление|Параметр сеанса|Параметр Сеанса)\b",
    re.I,
)
HOW_PROSE = re.compile(
    r"^(Добавлен|Для |В |По |Поскольку |Хранение |Создан|Создаем|Создаём|"
    r"Настраиваем|Если |При |Отчет|Отчёт|Использует|Не использует|НЕ |"
    r"Зависит|Не зависит|Себестоимость |Сам |Так как|Это |Дт |Чтобы )",
)


def strip_cut_ellipsis(text):
    text = text.replace("....", "…").replace("...", "…")
    if re.fullmatch(r"[.…]+", text.strip()):
        return ""
    text = re.sub(r"\s*…+\s*", " — ", text)
    text = re.sub(r"(?:\s*—\s*)+$", "", text)
    text = re.sub(r"[ \t]+", " ", text).strip(" \t-")
    return text.strip()


def humanize_kind(line):
    for src, dst in KIND_PREFIX:
        if not line.startswith(src):
            continue
        rest = line[len(src):]
        if src.endswith(".") and rest[:1].isalnum():
            continue
        if rest and rest[0] not in " .,:;":
            rest = " " + rest
        return (dst + rest).strip()
    return line


def comma_names(text):
    text = text.strip(" ,;")
    if not text or "," in text or "(" in text:
        return text
    parts = text.split()
    if len(parts) < 2:
        return text

    def identifier(part):
        return bool(re.match(r"^[A-ZА-ЯЁ][A-Za-zА-ЯЁа-яё0-9]*$", part))

    if not all(identifier(part) for part in parts):
        return text
    if not any(re.search(r"[a-zа-яё][A-ZА-ЯЁ]", part) for part in parts):
        if not all(re.match(r"^[A-ZА-ЯЁ][a-zа-яё]+$", part) for part in parts):
            return text
    return ", ".join(parts)


def split_resources(text):
    text = text.strip()
    if not text:
        return []
    parts = re.split(
        r"(?<=балансовый)\s+(?=[A-ZА-ЯЁ])|(?<=Балансовый)\s+(?=[A-ZА-ЯЁ])|"
        r"(?<=не балансовый)\s+(?=[A-ZА-ЯЁ])|(?<=Не балансовый)\s+(?=[A-ZА-ЯЁ])|"
        r"(?<=НЕ балансовый)\s+(?=[A-ZА-ЯЁ])",
        text,
        flags=re.I,
    )
    cleaned = [part.strip(" ;.") for part in parts if part.strip(" ;.")]
    return cleaned or [text]


def is_account_line(line):
    return bool(re.match(r"^Сч[её]т", line, re.I))


def is_short_value(line):
    if not line or len(line) > 90:
        return False
    if HOW_OBJECT.match(line) or HOW_FIELD.match(line) or HOW_PROSE.match(line):
        return False
    if is_account_line(line):
        return False
    if line.endswith(".") and len(line) > 40:
        return False
    return True


def format_subconto_tail(line):
    line = line.replace("ВидыСубконто", "субконто")
    line = re.sub(r"^Счет\s+", "Счёт ", line)
    line = re.sub(r"^Счет([A-ZА-ЯЁ])", r"Счёт \1", line)
    line = re.sub(r"\bСуммовой\s+([Дд]а|[Нн]ет)\b", r"суммовой: \1", line)
    line = re.sub(r"\bКоличественный\s+([Дд]а|[Нн]ет)\b", r"количественный: \1", line)
    line = re.sub(r"\bКоличественный\b", "количественный", line)
    line = re.sub(r"\bОбороты\s+([Дд]а|[Нн]ет)\b", r"обороты: \1", line)
    line = re.sub(r"\bпартия\b", "Партия", line)
    line = re.sub(r"\.\s+(?=обороты:)", "; ", line, flags=re.I)
    items = []
    for chunk in re.split(r"(?<=\.)\s+", line.strip()):
        chunk = chunk.strip(" .")
        if not chunk:
            continue
        pieces = re.split(
            r"(?<=обороты: Да)\s+(?=[A-ZА-ЯЁ])|(?<=обороты: да)\s+(?=[A-ZА-ЯЁ])|"
            r"(?<=обороты: Нет)\s+(?=[A-ZА-ЯЁ])|(?<=обороты: нет)\s+(?=[A-ZА-ЯЁ])|"
            r"(?<=суммовой: Да)\s+(?=[A-ZА-ЯЁ])|(?<=суммовой: да)\s+(?=[A-ZА-ЯЁ])|"
            r"(?<=суммовой: Нет)\s+(?=[A-ZА-ЯЁ])|(?<=суммовой: нет)\s+(?=[A-ZА-ЯЁ])",
            chunk,
        )
        for piece in pieces:
            if re.search(r"\bсубконто\b", piece, re.I):
                flags = re.split(
                    r",\s*(?=субконто\b)|,\s*(?=[^,]*\b(?:суммовой|обороты|количественный)\b)|"
                    r";\s*",
                    piece,
                    flags=re.I,
                )
            else:
                flags = re.split(r",\s*(?=субконто\b)|,\s*(?=[A-ZА-ЯЁa-zа-яё])", piece)
            current = ""
            for flag in flags:
                flag = flag.strip(" ,.")
                if not flag:
                    continue
                join_flag = re.match(
                    r"^(субконто|Суммовой|суммовой|Количественный|количественный|"
                    r"обороты|партия|Партия)\b",
                    flag,
                )
                keep_names = (
                    current.lower().startswith("субконто")
                    and not join_flag
                    and "обороты" not in flag.lower()
                    and "суммовой" not in flag.lower()
                )
                if current and (join_flag or keep_names):
                    current += (", " if keep_names else "; ") + flag
                else:
                    if current:
                        items.append(current)
                    current = flag
            if current:
                items.append(current)
    return items


def format_how_lines(text):
    raw_lines = [humanize_kind(strip_cut_ellipsis(line)) for line in text.splitlines()]
    lines = [line for line in raw_lines if line]
    out = []
    i = 0
    while i < len(lines):
        line = lines[i]
        field = HOW_FIELD.match(line)
        if field:
            label = field.group(1)
            value = field.group(2).strip(" :")
            values = [value] if value else []
            j = i + 1
            while j < len(lines) and (
                is_short_value(lines[j])
                or (
                    label.lower().startswith("регистратор")
                    and re.match(r"^Документ\s+.+$", lines[j].rstrip("."), re.I)
                    and not lines[j].endswith(".")
                    and (
                        j + 1 >= len(lines)
                        or not HOW_FIELD.match(lines[j + 1])
                    )
                )
            ):
                item = lines[j].strip(" ,;.")
                if label.lower().startswith("регистратор"):
                    item = re.sub(r"^Документ\s*", "", item, flags=re.I).strip(" ,;.")
                values.append(item)
                j += 1
            if values:
                split_values = []
                for item in values:
                    parts = re.split(
                        r"\s+(?=(?:Режим записи|Периодичность|Тип регистра)\b)",
                        item,
                    )
                    split_values.extend(part.strip(" ,;.") for part in parts if part.strip(" ,;."))
                values = split_values
            if label.lower().startswith("ресурс"):
                pieces = []
                for item in values:
                    pieces.extend(split_resources(item.strip(" ,")))
                if not pieces:
                    out.append("- Ресурсы: нет")
                else:
                    for piece in pieces:
                        out.append(f"- Ресурс: {piece.strip(' ,')}")
            elif label.lower().startswith("измерен"):
                if len(values) > 1 and all("," not in item for item in values):
                    joined = ", ".join(item.strip(" ,") for item in values)
                else:
                    joined = comma_names(", ".join(values) if values else "нет")
                out.append(f"- {label}: {joined or 'нет'}")
            elif label.lower().startswith("регистратор"):
                joined = comma_names(", ".join(v for v in values if v))
                if joined:
                    out.append(f"- Регистраторы: {joined}")
            elif label.lower().startswith("вид"):
                joined = comma_names(", ".join(values) if values else "")
                out.append(f"- {label}: {joined}".rstrip(": "))
                while j < len(lines) and is_account_line(lines[j]):
                    for item in format_subconto_tail(lines[j]):
                        out.append(f"- {item}")
                    j += 1
            else:
                joined = comma_names(", ".join(v for v in values if v))
                out.append(f"- {label}: {joined}" if joined else f"- {label}")
            i = j
            continue
        if HOW_OBJECT.match(line) or line.lower().startswith("виды субконто"):
            if out and out[-1] != "":
                out.append("")
            if line.lower().startswith("виды субконто"):
                value = line.split(":", 1)[1].strip() if ":" in line else ""
                out.append(f"Виды субконто: {comma_names(value)}" if value else "Виды субконто")
                j = i + 1
                consumed = False
                while j < len(lines) and (
                    is_account_line(lines[j])
                    or "субконто" in lines[j].lower()
                    or "суммовой" in lines[j].lower()
                ):
                    for item in format_subconto_tail(lines[j]):
                        out.append(f"- {item}")
                    j += 1
                    consumed = True
                if consumed:
                    i = j
                    continue
            else:
                out.append(line)
            i += 1
            continue
        if out and out[-1] != "" and not out[-1].startswith("- "):
            # keep short register properties under the object as list items
            if is_short_value(line) and HOW_OBJECT.match(out[-1] if out[-1] else ""):
                out.append(f"- {line}")
                i += 1
                continue
        if out and out[-1].startswith("- ") and is_short_value(line):
            out.append(f"- {line}")
            i += 1
            continue
        if is_account_line(line) and (
            "субконто" in line.lower()
            or "суммовой" in line.lower()
            or "количественный" in line.lower()
            or "валютный" in line.lower()
        ):
            if out and out[-1] != "":
                out.append("")
            for item in format_subconto_tail(line):
                out.append(f"- {item}")
            i += 1
            continue
        if out and out[-1] != "":
            out.append("")
        out.append(line)
        i += 1
    spaced = []
    for line in out:
        if line.startswith("- ") and spaced and spaced[-1] and not spaced[-1].startswith("- "):
            spaced.append("")
        spaced.append(line)
    text = "\n".join(spaced)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def format_how_blob(text):
    text = re.sub(r"\s+", " ", text).strip()
    text = strip_cut_ellipsis(text)
    for marker in MARKERS:
        start = 0
        while True:
            index = text.find(marker, start)
            if index < 0:
                break
            if index == 0 or (index > 0 and text[index - 1] in "([«"):
                start = index + len(marker)
                continue
            text = text[:index].rstrip() + "\n" + text[index:]
            start = index + len(marker) + 1
    return format_how_lines(text)


def format_how(text):
    text = text.replace("\r\n", "\n").strip()
    if not text:
        return ""
    if "\n" in text:
        return format_how_lines(text)
    return format_how_blob(text)


def object_body_without_code(body):
    lines = []
    in_code = False
    for line in body.splitlines():
        if line.startswith("```"):
            in_code = not in_code
            continue
        if in_code or line.startswith("#### "):
            continue
        lines.append(line)
    return "\n".join(lines).strip()


def field_name(item):
    return item.split(",")[0].strip()


def recorders_from_objects(objects):
    mapping = {}
    for name, body in objects:
        title = russianize_title(name)
        if not title.startswith("Документ "):
            continue
        doc = title[len("Документ "):].strip()
        props = russianize(object_body_without_code(body))
        match = re.search(r"(?m)^- Движения:\s*(.+)$", props)
        if not match:
            continue
        for register in [part.strip() for part in match.group(1).split(",") if part.strip()]:
            mapping.setdefault(register, [])
            if doc not in mapping[register]:
                mapping[register].append(doc)
    return mapping


def register_heading_name(line):
    text = line.strip().rstrip(".")
    lowered = text.lower()
    for prefix in (
        "регистр бухгалтерии ",
        "регистр накопления ",
        "регистр сведений ",
        "регистр расчёта ",
        "регистр расчета ",
    ):
        if lowered.startswith(prefix):
            return text[len(prefix):].strip(" .")
    return ""


def fill_empty_recorders(how, objects):
    if not how:
        return how
    mapping = recorders_from_objects(objects)
    lines = how.splitlines()
    current = ""
    out = []
    i = 0
    while i < len(lines):
        line = lines[i]
        heading = register_heading_name(line)
        if heading:
            current = heading
        if re.match(r"^- Регистраторы:\s*$", line):
            names = []
            for key, docs in mapping.items():
                if key.lower() == current.lower():
                    names = docs
                    break
            if names:
                out.append("- Регистраторы: " + ", ".join(names))
            i += 1
            while i < len(lines) and re.match(r"^- Регистраторы:\s*$", lines[i]):
                i += 1
            continue
        out.append(line)
        i += 1
    return "\n".join(out).strip()


def recorder_names_for(mapping, heading):
    for key, docs in mapping.items():
        if key.lower() == heading.lower():
            return docs
    return []


def ensure_recorders(how, objects):
    if not how:
        return how
    mapping = recorders_from_objects(objects)
    if not mapping:
        return how
    lines = how.splitlines()
    out = []
    current = ""
    seen = False

    def flush():
        nonlocal current, seen
        if current and not seen:
            names = recorder_names_for(mapping, current)
            if names:
                insert_at = len(out)
                while insert_at > 0 and out[insert_at - 1] == "":
                    insert_at -= 1
                out.insert(insert_at, "- Регистраторы: " + ", ".join(names))
        current = ""
        seen = False

    for line in lines:
        heading = register_heading_name(line)
        if heading:
            flush()
            current = heading
            seen = False
            out.append(line)
            continue
        if current:
            if line.startswith("- Регистраторы:"):
                seen = True
            elif line and not line.startswith("- ") and (
                HOW_OBJECT.match(line)
                or line.startswith("Документ")
                or HOW_PROSE.match(line)
            ):
                flush()
        out.append(line)
    flush()
    return "\n".join(out).strip()


def how_from_objects(objects):
    mapping = recorders_from_objects(objects)
    blocks = []
    for name, body in objects:
        title = russianize_title(name)
        if is_uuid(title):
            continue
        props = russianize(object_body_without_code(body))
        interesting = title.startswith(
            (
                "Регистр",
                "План",
                "Документ",
                "Справочник",
                "Задача",
                "Бизнес-процесс",
                "Перечисление",
                "Отчёт",
                "Отчет",
            )
        ) or "предопредел" in title.lower() or title.startswith("Карта")
        if not interesting:
            continue
        bullets = []
        nested = ""
        pending = []
        for raw in props.splitlines():
            line = raw.strip()
            if not line or line == title.split(" ", 1)[-1]:
                continue
            if line.startswith("- "):
                item = line[2:].strip()
                if item.endswith(":") and item[:-1] in (
                    "Измерения",
                    "Ресурсы",
                    "Реквизиты",
                    "Реквизиты адресации",
                ):
                    if nested and pending:
                        bullets.append(f"- {nested}: {', '.join(pending)}")
                    nested = item[:-1]
                    pending = []
                    continue
                if nested:
                    pending.append(field_name(item))
                    continue
                bullets.append(f"- {item}")
                continue
            if nested and pending:
                bullets.append(f"- {nested}: {', '.join(pending)}")
                nested = ""
                pending = []
            if line.startswith("- "):
                continue
            if ":" in line and not line.startswith("http"):
                bullets.append(f"- {line}")
            elif title.startswith("План счетов") or "предопредел" in title.lower():
                bullets.append(f"- {line.lstrip('- ').strip()}")
        if nested and pending:
            bullets.append(f"- {nested}: {', '.join(pending)}")
        register_name = register_heading_name(title)
        if register_name:
            for key, docs in mapping.items():
                if key.lower() == register_name.lower():
                    bullets.append("- Регистраторы: " + ", ".join(docs))
                    break
        if not bullets and not props:
            if title.startswith(("Справочник", "Отчёт", "Отчет", "Перечисление")):
                continue
        block = [title, ""]
        if bullets:
            block.extend(bullets)
        elif props:
            block.append(props)
        else:
            continue
        blocks.append("\n".join(block))
    return "\n\n".join(blocks).strip()


def result_how(parsed):
    how = format_how(russianize(parsed["how"]))
    how = fill_empty_recorders(how, parsed["objects"])
    how = ensure_recorders(how, parsed["objects"])
    if how and not re.search(r"(?m)^\s*[-*]\s+\S", how):
        lines = [line.strip() for line in how.splitlines() if line.strip()]
        if len(lines) >= 2:
            how = "\n".join(f"- {line}" for line in lines)
    if how:
        return how
    return how_from_objects(parsed["objects"])


def extract_configurator(text):
    match = re.search(
        r"(?ms)^## Что важно в конфигураторе\n.*?(?=^## |\Z)",
        text,
    )
    return match.group(0).strip() if match else ""


def theme_of(how, fallback):
    text = format_how(how).split("\n\n", 1)[0].strip()
    text = re.sub(r"\s+", " ", text)
    if not text:
        return fallback
    if len(text) <= 220:
        return text
    dot = text.find(". ")
    if 40 <= dot <= 220:
        return text[: dot + 1]
    window = text[:220]
    for sep in (". ", "; ", ", ", " "):
        cut = window.rfind(sep)
        if cut >= 80:
            piece = window[:cut].rstrip(" ,;.")
            words = piece.split()
            while words and words[-1].lower() in {"и", "с", "в", "на", "по", "для", "или", "а", "но", "к", "от", "до", "из"}:
                words.pop()
            piece = " ".join(words).rstrip(" ,;.")
            if piece:
                return piece + "."
    return window.rstrip(" ,;.") + "."


def parse_note(text):
    lines = text.splitlines()
    book = ""
    preamble = []
    pdf_missing = False
    how = ""
    for i, line in enumerate(lines):
        if line.startswith("## "):
            break
        if line.startswith("# "):
            continue
        if line.startswith("Сборник 2022:"):
            book = line.strip()
            continue
        if line.startswith("PDF описывает"):
            continue
        if line.startswith("В PDF описания"):
            pdf_missing = True
            continue
        if line.strip():
            preamble.append(line.strip())
    if "## Как решено" in text:
        block = text.split("## Как решено", 1)[1].split("\n## ", 1)[0]
        kept = []
        for paragraph in re.split(r"\n\s*\n", block):
            paragraph = paragraph.strip()
            if not paragraph:
                continue
            if paragraph.startswith("PDF описывает") or paragraph.startswith("Ниже то, что реально"):
                continue
            if paragraph.startswith("В PDF описания"):
                pdf_missing = True
                continue
            if paragraph.startswith("В оглавлении"):
                preamble.append(paragraph)
                continue
            kept.append(paragraph)
        how = "\n\n".join(kept)
    objects = []
    if "## Объекты раздела" in text:
        rest = text.split("## Объекты раздела", 1)[1]
        for part in re.split(r"\n### ", rest):
            part = part.strip()
            if not part:
                continue
            name, _, body = part.partition("\n")
            objects.append((name.strip(), body.strip()))
    return {
        "book": book,
        "preamble": preamble,
        "pdf_missing": pdf_missing,
        "how": how,
        "objects": objects,
    }


def russianize(text):
    text = re.sub(r"ActionPeriodUse:\s*true", "Период действия: да", text)
    text = re.sub(r"ActionPeriodUse:\s*false", "Период действия: нет", text)
    for src, dst in TYPE_REFS:
        text = text.replace(src, dst)
    for src, dst in WORDS:
        text = re.sub(rf"\b{src}\b", dst, text)
    return text


def russianize_title(name):
    match = re.fullmatch(r"([A-Za-z]+)\.(.+)", name)
    if match and match.group(1) in HEAD_CLASS:
        return f"{HEAD_CLASS[match.group(1)]} {match.group(2)}"
    return russianize(name)


def module_rel(title):
    match = re.search(r"`([^`]+\.bsl)`", title)
    return match.group(1) if match else ""


def module_caption(rel):
    parts = rel.replace("\\", "/").split("/")
    filename = parts[-1]
    if filename in (
        "SessionModule.bsl",
        "ManagedApplicationModule.bsl",
        "OrdinaryApplicationModule.bsl",
        "ExternalConnectionModule.bsl",
    ):
        return MODULE_FILE[filename]
    if len(parts) < 4:
        return rel
    kind = KIND_RU.get(parts[2], parts[2])
    obj = parts[3]
    if "Forms" in parts and filename == "Module.bsl":
        form = parts[parts.index("Forms") + 1]
        return f'{kind} - "{obj} - {form} - МодульФормы"'
    if filename == "Module.bsl" and "CommonModules" in parts:
        name = parts[parts.index("CommonModules") + 1]
        return f'Общие модули - "{name} - Модуль"'
    if filename in MODULE_FILE:
        return f'{kind} - "{obj} - {MODULE_FILE[filename]}"'
    return rel


def load_module(rel):
    path = ROOT / "src" / rel.replace("\\", "/")
    if not path.exists():
        return None
    text = path.read_text(encoding="utf-8-sig")
    text = text.replace("\t", "    ").replace("\r\n", "\n").replace("\r", "\n")
    return text.strip("\n") + "\n"


def tag_name(node):
    return node.tag.rsplit("}", 1)[-1]


def node_type(node):
    for key, value in node.attrib.items():
        if key.endswith("type"):
            return value.rsplit(":", 1)[-1]
    return ""


def child_text(node, name):
    for child in node:
        if tag_name(child) == name and child.text and child.text.strip():
            return child.text.strip()
    return ""


def ru_content(node):
    for item in node.iter():
        if tag_name(item) == "content" and item.text and item.text.strip():
            return item.text.strip()
    return ""


def design_values(node):
    values = []
    for item in node.iter():
        if node_type(item) == "DesignTimeValue" and item.text and item.text.strip():
            values.append(item.text.strip())
    return values


OUTPUT_VALUES = {
    "SeparatelyAndInTotalsOnly": "отдельно и только в итогах",
    "Separately": "отдельно",
    "Together": "вместе",
    "None": "не выводить",
    "Begin": "в начале",
    "End": "в конце",
    "BeginAndEnd": "в начале и в конце",
    "DontOutput": "не выводить",
    "Output": "выводить",
    "Auto": "авто",
    "DontUse": "не использовать",
}
COMPARE = {
    "Equal": "равно",
    "NotEqual": "не равно",
    "Greater": "больше",
    "GreaterOrEqual": "больше или равно",
    "Less": "меньше",
    "LessOrEqual": "меньше или равно",
    "InList": "в списке",
    "InListByHierarchy": "в списке по иерархии",
    "InHierarchy": "в иерархии",
    "NotInHierarchy": "не в иерархии",
    "Contains": "содержит",
    "NotContains": "не содержит",
    "Filled": "заполнено",
    "NotFilled": "не заполнено",
    "BeginsWith": "начинается с",
    "Like": "подобно",
}
GROUP_TYPE = {
    "Hierarchy": "иерархия",
    "HierarchyOnly": "только иерархия",
}
ORDER_RU = {
    "Asc": "по возрастанию",
    "Desc": "по убыванию",
}
APPEAR_ALIGN = {
    "Left": "слева",
    "Center": "по центру",
    "Right": "справа",
    "Justify": "по ширине",
}


def report_object_name(title):
    for prefix in ("Отчёт ", "Отчет "):
        if title.startswith(prefix):
            return title[len(prefix):].strip()
    return ""


def lws_title(node):
    for part in node:
        if tag_name(part) == "lwsTitle":
            return ru_content(part)
    return ""


def parse_selection(node, indent=0):
    lines = []
    pad = "  " * indent
    for item in node:
        if tag_name(item) != "item":
            continue
        kind = node_type(item)
        if kind == "SelectedItemFolder":
            title = lws_title(item)
            place = child_text(item, "placement")
            place_ru = {"Vertically": "вертикально", "Horizontally": "горизонтально"}.get(place, "")
            head = title or "Группа колонок"
            if place_ru:
                head += f", {place_ru}"
            lines.append(f"{pad}- {head}")
            lines.extend(parse_selection(item, indent + 1))
        elif kind == "SelectedItemField":
            field = child_text(item, "field")
            title = lws_title(item)
            if title and title != field:
                lines.append(f"{pad}- {field}, «{title}»")
            else:
                lines.append(f"{pad}- {field}")
        elif kind == "SelectedItemAuto":
            lines.append(f"{pad}- авто")
    return lines


def has_child(node, name):
    return any(tag_name(child) == name for child in node)


def group_field_labels(node):
    fields = []
    for group in node:
        if tag_name(group) != "groupItems":
            continue
        for field_item in group:
            field = child_text(field_item, "field")
            if not field:
                continue
            extra = GROUP_TYPE.get(child_text(field_item, "groupType"), "")
            fields.append(f"{field}, {extra}" if extra else field)
    return fields


def order_labels(node):
    labels = []
    for child in node:
        if tag_name(child) != "order":
            continue
        for item in child:
            if tag_name(item) != "item" or node_type(item) != "OrderItemField":
                continue
            field = child_text(item, "field")
            if not field:
                continue
            direction = ORDER_RU.get(child_text(item, "orderType"), child_text(item, "orderType"))
            labels.append(f"{field} {direction}".strip())
    return labels


def output_param_lines(node):
    lines = []
    for param in node:
        parameter = ""
        value = ""
        for part in param:
            if tag_name(part) == "parameter" and part.text:
                parameter = part.text.strip()
            elif tag_name(part) == "value" and part.text and part.text.strip():
                value = OUTPUT_VALUES.get(part.text.strip(), part.text.strip())
        if parameter and value and parameter not in {"МакетОформления", "ТипДиаграммы"}:
            lines.append(f"- {parameter}: {value}")
        elif parameter == "МакетОформления" and value:
            lines.append(f"- Макет оформления: {value}")
    return lines


def is_group_node(item):
    kind = node_type(item)
    if kind == "StructureItemGroup":
        return True
    return kind == "" and (has_child(item, "groupItems") or child_text(item, "name"))


def parse_group_item(item, indent=0):
    pad = "  " * indent
    fields = group_field_labels(item)
    name = child_text(item, "name")
    label = ", ".join(fields) if fields else (name or "без полей")
    lines = [f"{pad}- {label}"]
    orders = order_labels(item)
    if orders:
        lines.append(f"{pad}  - порядок: {', '.join(orders)}")
    lines.extend(parse_structure(item, indent + 1))
    return lines


def parse_table_axis(axis, title, indent):
    pad = "  " * indent
    fields = group_field_labels(axis)
    label = ", ".join(fields) if fields else "без полей"
    lines = [f"{pad}- {title}: {label}"]
    orders = order_labels(axis)
    if orders:
        lines.append(f"{pad}  - порядок: {', '.join(orders)}")
    lines.extend(parse_structure(axis, indent + 1))
    return lines


def parse_table(item, indent=0):
    pad = "  " * indent
    lines = [f"{pad}- таблица"]
    for child in item:
        name = tag_name(child)
        if name == "column":
            lines.extend(parse_table_axis(child, "колонки", indent + 1))
        elif name == "row":
            lines.extend(parse_table_axis(child, "строки", indent + 1))
        elif name == "outputParameters":
            for line in output_param_lines(child):
                lines.append(f"{pad}  {line}")
    return lines


def parse_structure(node, indent=0):
    lines = []
    for item in node:
        if tag_name(item) != "item":
            continue
        kind = node_type(item)
        if kind == "StructureItemTable":
            lines.extend(parse_table(item, indent))
        elif is_group_node(item):
            lines.extend(parse_group_item(item, indent))
    return lines


def appearance_value(node):
    kind = node_type(node)
    text = (node.text or "").strip()
    if kind == "Font" or "Font" in kind:
        flags = []
        if node.attrib.get("bold") == "true":
            flags.append("жирный")
        if node.attrib.get("italic") == "true":
            flags.append("курсив")
        if node.attrib.get("underline") == "true":
            flags.append("подчёркнутый")
        return ", ".join(flags) if flags else "шрифт"
    if text in APPEAR_ALIGN:
        return APPEAR_ALIGN[text]
    local = ru_content(node)
    if local:
        return local
    mapped = OUTPUT_VALUES.get(text, "")
    if mapped:
        return mapped
    return text


def nonempty_items(node, name):
    for child in node:
        if tag_name(child) != name:
            continue
        return any(tag_name(item) == "item" for item in child)
    return False


def parse_conditional(settings):
    lines = []
    for block in settings:
        if tag_name(block) != "conditionalAppearance":
            continue
        for item in block:
            if tag_name(item) != "item":
                continue
            has_filter = nonempty_items(item, "filter")
            has_selection = nonempty_items(item, "selection")
            if not has_filter and not has_selection:
                continue
            bits = []
            if has_filter:
                for child in item:
                    if tag_name(child) == "filter":
                        bits.extend(line[2:] if line.startswith("- ") else line for line in parse_filters(child))
            if has_selection:
                fields = []
                for child in item:
                    if tag_name(child) == "selection":
                        fields.extend(parse_selection(child))
                if fields:
                    bits.append("поля " + ", ".join(field[2:] if field.startswith("- ") else field for field in fields))
            looks = []
            for child in item:
                if tag_name(child) != "appearance":
                    continue
                for param in child:
                    key = ""
                    value = ""
                    for part in param:
                        if tag_name(part) == "parameter":
                            key = (part.text or "").strip()
                        elif tag_name(part) == "value":
                            value = appearance_value(part)
                    if key and value:
                        looks.append(f"{key}: {value}")
                    elif key:
                        looks.append(key)
            condition = "; ".join(bits) if bits else "без условия"
            appearance = ", ".join(looks) if looks else "оформление"
            lines.append(f"- {condition} → {appearance}")
    return lines


def parse_filters(node, indent=0):
    lines = []
    pad = "  " * indent
    for item in node:
        if tag_name(item) != "item":
            continue
        kind = node_type(item)
        if kind == "FilterItemGroup":
            group_type = child_text(item, "groupType") or "И"
            lines.append(f"{pad}- группа {group_type}")
            lines.extend(parse_filters(item, indent + 1))
        elif kind == "FilterItemComparison":
            left = child_text(item, "left")
            compare = COMPARE.get(child_text(item, "comparisonType"), child_text(item, "comparisonType"))
            right = child_text(item, "right") or ", ".join(design_values(item))
            user = "пользовательская настройка" if any(tag_name(part) == "userSettingID" for part in item) else ""
            tail = f", {user}" if user else ""
            lines.append(f"{pad}- {left} {compare} {right}{tail}".rstrip())
    return lines


def describe_schema(path):
    root = ET.parse(path).getroot()
    lines = ["Основная схема компоновки данных.", ""]
    for dataset in root:
        if tag_name(dataset) != "dataSet":
            continue
        name = child_text(dataset, "name") or "Набор"
        query = child_text(dataset, "query")
        fields = []
        for field in dataset:
            if tag_name(field) != "field":
                continue
            path_name = child_text(field, "dataPath")
            title = ""
            roles = []
            fmt = ""
            for part in field:
                if tag_name(part) == "title":
                    title = ru_content(part)
                elif tag_name(part) == "role":
                    for role in part:
                        if (role.text or "").strip().lower() == "true":
                            role_name = {
                                "dimension": "измерение",
                                "period": "период",
                                "account": "счёт",
                                "balance": "остаток",
                                "ignoreNullValues": "пропускать пустые",
                            }.get(tag_name(role), tag_name(role))
                            roles.append(role_name)
                elif tag_name(part) == "appearance":
                    seen_format = False
                    for item in part.iter():
                        if tag_name(item) == "parameter" and (item.text or "").strip() == "Формат":
                            seen_format = True
                        elif seen_format and tag_name(item) == "content" and item.text and item.text.strip():
                            fmt = item.text.strip()
                            seen_format = False
            if not title and not roles:
                continue
            label = path_name
            if title and title != path_name:
                label += f", «{title}»"
            if roles:
                label += ", " + ", ".join(roles)
            if fmt:
                label += f", формат {fmt}"
            fields.append(f"- {label}")
        lines.append(f"#### Набор {name}")
        lines.append("")
        if query:
            lines.append("Запрос:")
            lines.append("")
            lines.append(fence_bsl(query.replace("\t", "    ").strip() + "\n"))
            lines.append("")
        if fields:
            lines.append("Поля:")
            lines.append("")
            lines.extend(fields)
            lines.append("")
    calculated = []
    for field in root:
        if tag_name(field) != "calculatedField":
            continue
        title = ""
        for part in field:
            if tag_name(part) == "title":
                title = ru_content(part)
        path_name = child_text(field, "dataPath")
        expression = child_text(field, "expression")
        label = title or path_name
        calculated.append(f"- {label}: `{expression}`")
    if calculated:
        lines += ["#### Вычисляемые поля", ""] + calculated + [""]
    resources = []
    for field in root:
        if tag_name(field) != "totalField":
            continue
        path_name = child_text(field, "dataPath")
        expression = child_text(field, "expression")
        group = child_text(field, "group")
        suffix = f", группировка {group}" if group else ""
        resources.append(f"- {path_name} = `{expression}`{suffix}")
    if resources:
        lines += ["#### Ресурсы", ""] + resources + [""]
    parameters = []
    for param in root:
        if tag_name(param) != "parameter":
            continue
        name = child_text(param, "name")
        title = ""
        for part in param:
            if tag_name(part) == "title":
                title = ru_content(part)
        values = design_values(param)
        restricted = child_text(param, "useRestriction").lower() == "true"
        access = "запрет изменения" if restricted else "можно менять"
        shown = title or name
        if values:
            shown += " = " + ", ".join(values)
        shown += f", {access}"
        parameters.append(f"- {shown}")
    if parameters:
        lines += ["#### Параметры", ""] + parameters + [""]
    variant = None
    for item in root:
        if tag_name(item) == "settingsVariant":
            variant = item
            break
    settings = None
    if variant is not None:
        for item in variant:
            if tag_name(item) == "settings":
                settings = item
                break
    if settings is not None:
        for item in settings:
            if tag_name(item) == "selection":
                selected = parse_selection(item)
                if selected:
                    lines += ["#### Выбранные поля", ""] + selected + [""]
            elif tag_name(item) == "filter":
                filters = parse_filters(item)
                if filters:
                    lines += ["#### Отбор", ""] + filters + [""]
        orders = order_labels(settings)
        if orders:
            lines += ["#### Порядок", ""] + [f"- {item}" for item in orders] + [""]
        groups = parse_structure(settings)
        if groups:
            lines += ["#### Группировки", ""] + groups + [""]
        appearance = parse_conditional(settings)
        if appearance:
            lines += ["#### Условное оформление", ""] + appearance + [""]
        output = []
        for item in settings:
            if tag_name(item) != "outputParameters":
                continue
            output.extend(output_param_lines(item))
        if output:
            lines += ["#### Вывод", ""] + output + [""]
        user_params = []
        for item in settings:
            if tag_name(item) != "dataParameters":
                continue
            for param in item:
                if tag_name(param) != "item":
                    continue
                name = ""
                date = ""
                user = False
                enabled = True
                for part in param:
                    if tag_name(part) == "parameter" and part.text:
                        name = part.text.strip()
                    elif tag_name(part) == "use" and (part.text or "").strip().lower() == "false":
                        enabled = False
                    elif tag_name(part) == "userSettingID":
                        user = True
                    elif tag_name(part) == "value":
                        for inner in part.iter():
                            if tag_name(inner) == "date" and inner.text and not inner.text.startswith("0001"):
                                date = inner.text[:10]
                if user and name:
                    extra = f" = {date}" if date else ""
                    state = "" if enabled else ", в варианте выключен"
                    user_params.append(f"- {name}{extra}{state}")
        if user_params:
            lines += ["#### Параметры варианта", ""] + user_params + [""]
    layouts = describe_layouts(root)
    if layouts:
        lines += ["#### Макет", ""] + layouts + [""]
    return "\n".join(lines).rstrip() + "\n"


LAYOUT_PLACE = {
    "groupTemplate": "макет группировки",
    "groupHeaderTemplate": "заголовок группировки",
    "groupFooterTemplate": "подвал группировки",
}
LAYOUT_TYPE = {
    "Header": "шапка",
    "Footer": "подвал",
    "HierarchicalHeader": "шапка иерархии",
    "OverallHeader": "общая шапка",
    "OverallFooter": "общий подвал",
}
ALIGN = {
    "Center": "center",
    "Left": "left",
    "Right": "right",
    "Justify": "justify",
}


def html_text(text):
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def appearance_map(node):
    found = {}
    for item in node:
        if tag_name(item) != "appearance":
            continue
        for part in item:
            if tag_name(part) != "item":
                continue
            key = ""
            value = ""
            attrs = {}
            for child in part:
                if tag_name(child) == "parameter":
                    key = (child.text or "").strip()
                elif tag_name(child) == "value":
                    value = (child.text or "").strip()
                    attrs = {name.rsplit("}", 1)[-1]: attr for name, attr in child.attrib.items()}
            if key:
                found[key] = (value, attrs)
    return found


def cell_pieces(cell):
    parts = []
    for item in cell:
        if tag_name(item) != "item" or node_type(item) != "Field":
            continue
        for child in item:
            if tag_name(child) != "value":
                continue
            if node_type(child) == "Parameter":
                parts.append(("parameter", f"[{(child.text or '').strip()}]"))
                continue
            piece = ""
            for inner in child.iter():
                if tag_name(inner) == "content" and inner.text:
                    piece = inner.text
                    break
            if piece:
                parts.append(("text", piece))
    return parts


def cell_text(cell):
    return "".join(piece for _, piece in cell_pieces(cell)).strip()


def cell_fill(cell):
    kinds = {kind for kind, _ in cell_pieces(cell)}
    if "parameter" in kinds and "text" in kinds:
        return "Шаблон"
    return ""


def parse_area_rows(area):
    rows = []
    for row in area:
        if tag_name(row) != "item" or node_type(row) != "TableRow":
            continue
        cells = []
        for cell in row:
            if tag_name(cell) != "tableCell":
                continue
            look = appearance_map(cell)
            font = look.get("Шрифт", ("", {}))[1]
            align = ALIGN.get(look.get("ГоризонтальноеПоложение", ("", {}))[0], "")
            cells.append({
                "text": cell_text(cell),
                "fill": cell_fill(cell),
                "bold": font.get("bold") == "true",
                "align": align,
                "merge_h": look.get("ОбъединятьПоГоризонтали", ("", {}))[0] == "true",
                "merge_v": look.get("ОбъединятьПоВертикали", ("", {}))[0] == "true",
            })
        rows.append(cells)
    return rows


def place_area(rows):
    logical = []
    for row in rows:
        current = None
        col = 0
        placed = []
        for cell in row:
            if cell["merge_h"] and current is not None:
                current["colspan"] += 1
                if cell["text"]:
                    current["text"] = (current["text"] + " " + cell["text"]).strip()
                if cell["fill"]:
                    current["fill"] = cell["fill"]
                col += 1
                continue
            current = {
                "text": cell["text"],
                "fill": cell["fill"],
                "bold": cell["bold"],
                "align": cell["align"],
                "merge_v": cell["merge_v"],
                "col": col,
                "colspan": 1,
                "rowspan": 1,
                "skip": False,
            }
            placed.append(current)
            col += 1
        logical.append(placed)
    for index, row in enumerate(logical):
        bumped = set()
        for cell in row:
            if not cell["merge_v"]:
                continue
            target = None
            for previous in reversed(logical[:index]):
                for prev in previous:
                    if prev["skip"]:
                        continue
                    if prev["col"] <= cell["col"] < prev["col"] + prev["colspan"]:
                        target = prev
                        break
                if target:
                    break
            if target is not None and id(target) not in bumped:
                target["rowspan"] += 1
                bumped.add(id(target))
            cell["skip"] = True
    return logical


def layout_table(rows):
    body = [
        '<table style="border-collapse:collapse;margin:0.4em 0 0.8em;width:auto">',
    ]
    for row in place_area(rows):
        cells = []
        for cell in row:
            if cell["skip"]:
                continue
            style = [
                "border:1px solid rgba(127,127,127,.45)",
                "padding:0.35em 0.7em",
                "vertical-align:middle",
            ]
            if cell["align"]:
                style.append(f"text-align:{cell['align']}")
            if cell["bold"]:
                style.append("font-weight:700")
            if not cell["text"]:
                style.append("height:0.55em")
            attrs = f' style="{";".join(style)}"'
            if cell["colspan"] > 1:
                attrs += f' colspan="{cell["colspan"]}"'
            if cell["rowspan"] > 1:
                attrs += f' rowspan="{cell["rowspan"]}"'
            text = html_text(cell["text"]) if cell["text"] else "&#160;"
            cells.append(f"<td{attrs}>{text}</td>")
        if cells:
            body.append("<tr>" + "".join(cells) + "</tr>")
    body.append("</table>")
    fills = []
    seen = set()
    for row in place_area(rows):
        for cell in row:
            if cell["skip"] or cell["fill"] != "Шаблон" or not cell["text"]:
                continue
            if cell["text"] in seen:
                continue
            seen.add(cell["text"])
            fills.append(cell["text"])
    if fills:
        body.append("")
        body.append("Свойства ячеек:")
        body.append("")
        for text in fills:
            body.append(f"- «{text}»: Заполнение = Шаблон")
    return body


def describe_layouts(root):
    areas = []
    for item in root:
        if tag_name(item) != "template":
            continue
        name = child_text(item, "name")
        area = None
        for child in item:
            if tag_name(child) == "template" and node_type(child) == "AreaTemplate":
                area = child
                break
        if area is None:
            continue
        rows = parse_area_rows(area)
        if not rows:
            continue
        params = []
        for child in item:
            if tag_name(child) != "parameter":
                continue
            param_name = child_text(child, "name")
            expression = child_text(child, "expression")
            if param_name:
                params.append((param_name, expression))
        areas.append((name, rows, params))
    if not areas:
        return []
    used = {}
    for item in root:
        place = LAYOUT_PLACE.get(tag_name(item))
        if not place:
            continue
        template_name = child_text(item, "template")
        group = child_text(item, "groupName") or child_text(item, "groupField") or "без имени"
        kind = LAYOUT_TYPE.get(child_text(item, "templateType"), child_text(item, "templateType"))
        label = f"{place} «{group}»"
        if kind:
            label += f", {kind}"
        used.setdefault(template_name, []).append(label)
    lines = []
    for name, rows, params in areas:
        title = f"**{name}**" if name else "**Макет**"
        assignments = used.get(name, [])
        if assignments:
            title += " — " + "; ".join(assignments)
        lines += [title, ""]
        lines.extend(layout_table(rows))
        lines.append("")
        if params:
            lines.append("Параметры макета:")
            lines.append("")
            lines.append("| Имя параметра | Выражение |")
            lines.append("| --- | --- |")
            for param_name, expression in params:
                shown = f"`{expression}`" if expression else "без выражения"
                lines.append(f"| {param_name} | {shown.replace('|', '\\|')} |")
            lines.append("")
    return lines


def describe_report(dump_path, title):
    name = report_object_name(title)
    if not name:
        return ""
    folder = ROOT / dump_path / "Reports" / name
    meta = folder.with_suffix(".xml")
    if not meta.exists():
        return f"**{title}.** В выгрузке этого раздела отчёта нет.\n"
    synonym = ""
    schema_name = ""
    try:
        report = ET.parse(meta).getroot()
        for item in report.iter():
            if tag_name(item) == "Synonym" and not synonym:
                synonym = ru_content(item)
            if tag_name(item) == "MainDataCompositionSchema" and item.text:
                schema_name = item.text.strip().split(".")[-1]
    except ET.ParseError:
        synonym = ""
    template = None
    templates = list((folder / "Templates").glob("*/Ext/Template.xml")) if (folder / "Templates").exists() else []
    for path in templates:
        if path.parent.parent.name == schema_name:
            template = path
            break
    if template is None and templates:
        template = templates[0]
    head = f"### {title}"
    if synonym and synonym != name:
        head += f"\n\n{synonym}."
    if template is None:
        return head + "\n\nСхемы компоновки нет. Отчёт собирается формой, её модуль в разделе выше.\n"
    try:
        body = describe_schema(template)
    except ET.ParseError:
        return head + "\n\nСхему компоновки не удалось прочитать.\n"
    return head + "\n\n" + body


def fence_bsl(code):
    tick = "```"
    while tick in code:
        tick += "`"
    return f"{tick}bsl\n{code}{tick}"


def split_body(body):
    props = []
    codes = []
    lines = body.splitlines()
    i = 0
    while i < len(lines):
        if lines[i].startswith("#### "):
            title = lines[i][5:].strip()
            i += 1
            if i < len(lines) and lines[i].startswith("```"):
                fence = [lines[i]]
                i += 1
                while i < len(lines) and not lines[i].startswith("```"):
                    fence.append(lines[i])
                    i += 1
                if i < len(lines):
                    fence.append(lines[i])
                    i += 1
                codes.append((title, "\n".join(fence)))
            continue
        props.append(lines[i])
        i += 1
    return "\n".join(props).strip(), codes


TYPE_TOKEN = re.compile(
    r"^(?:Число|Строка|Дата|Булево|ХранилищеЗначения)$|Ссылка\.|Ref\."
)
FIELD_MODIFIERS = (
    "параметры выбора",
    "запрет незаполненных",
    "основной отбор",
    "ведущее",
    "индексировать",
)
FIELD_HEAD = re.compile(
    r"^(\s*)- (Реквизиты(?: адресации)?|Табличная часть [^:]+): (.+)$"
)


def is_field_type(token):
    return bool(TYPE_TOKEN.search(token.strip()))


def is_field_modifier(token):
    low = token.strip().casefold()
    return any(low.startswith(prefix) for prefix in FIELD_MODIFIERS)


def split_semicolon_fields(text):
    parts = [part.strip() for part in text.split(";") if part.strip()]
    return parts if len(parts) >= 2 else None


def split_pair_fields(text):
    tokens = [part.strip() for part in text.split(",") if part.strip()]
    if len(tokens) < 4:
        return None
    fields = []
    index = 0
    while index < len(tokens):
        name = tokens[index]
        if index + 1 >= len(tokens) or not is_field_type(tokens[index + 1]):
            return None
        extras = [tokens[index + 1]]
        index += 2
        while index < len(tokens) and is_field_modifier(tokens[index]):
            extras.append(tokens[index])
            index += 1
        fields.append(name + ", " + ", ".join(extras))
    return fields if len(fields) >= 2 else None


def list_indent_unit(lines):
    indents = []
    for line in lines:
        stripped = line.lstrip(" ")
        if stripped.startswith("- "):
            indents.append(len(line) - len(stripped))
    positive = [item for item in indents if item]
    return min(positive) if positive else 4


def normalize_list_indent(lines):
    unit = list_indent_unit(lines)
    if unit == 4:
        return lines
    out = []
    for line in lines:
        stripped = line.lstrip(" ")
        if stripped.startswith("- "):
            level = (len(line) - len(stripped)) // unit
            line = (" " * (level * 4)) + stripped
        out.append(line)
    return out


def expand_field_lines(lines):
    out = []
    for line in lines:
        match = FIELD_HEAD.match(line)
        if not match:
            out.append(line)
            continue
        indent, label, body = match.group(1), match.group(2), match.group(3).strip()
        fields = split_semicolon_fields(body) or split_pair_fields(body)
        if not fields:
            out.append(line)
            continue
        child = indent + "    "
        out.append(f"{indent}- {label}:")
        for field in fields:
            out.append(f"{child}- {field}")
    return out


def separate_leading_lists(lines):
    spaced = []
    for line in lines:
        stripped = line.lstrip(" ")
        if stripped.startswith("- ") and spaced and spaced[-1].strip():
            previous = spaced[-1].lstrip(" ")
            if not previous.startswith("- "):
                spaced.append("")
        spaced.append(line)
    return spaced


def stack_props(text):
    """Список после строки-синонима и длинные реквизиты — отдельными строками."""
    if not text or not text.strip():
        return text
    lines = normalize_list_indent(text.splitlines())
    lines = expand_field_lines(lines)
    lines = separate_leading_lists(lines)
    return "\n".join(lines)


def detail(title, body):
    safe = title.replace('"', "")
    body = stack_props(body)
    out = [f'??? note "{safe}"', ""]
    for line in body.splitlines():
        out.append("    " + line if line else "    ")
    out.append("")
    return "\n".join(out)


UUID_NAME = re.compile(
    r"^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$"
)
MOVEMENT_NAME = re.compile(r"Движения\.([A-Za-zА-Яа-яЁё0-9_]+)")
REGISTER_PREFIX = (
    "Регистр накопления ",
    "Регистр бухгалтерии ",
    "Регистр сведений ",
    "Регистр расчета ",
    "Регистр расчёта ",
)


def is_uuid(name):
    return bool(UUID_NAME.match(name.strip()))


def section_registers(names):
    found = []
    for name in names:
        for prefix in REGISTER_PREFIX:
            if name.startswith(prefix):
                found.append(name[len(prefix):].strip())
    return found


def writes_section(code, registers):
    if not code or not registers:
        return True
    written = set(MOVEMENT_NAME.findall(code))
    if not written:
        return True
    return any(name in written for name in registers)


PROC_HEAD = re.compile(r"(?im)^[ \t]*(?:Процедура|Функция)\s+(\w+)")
PROC_END = re.compile(r"(?im)^[ \t]*Конец(?:Процедуры|Функции)\b")
REG_MENTION = re.compile(
    r"(?:Движения|РегистрНакопления|РегистрБухгалтерии|РегистрСведений|РегистрРасчета)"
    r"\.([A-Za-zА-Яа-яЁё0-9_]+)"
)
ACCOUNT_MARK = re.compile(r"\bСчетДт\b|\bСчетКт\b|ПланыСчетов")


def procedure_spans(code):
    heads = list(PROC_HEAD.finditer(code))
    if not heads:
        return "", []
    spans = []
    preamble = []
    prev = 0
    for head in heads:
        end_match = PROC_END.search(code, head.end())
        end = end_match.end() if end_match else len(code)
        if end < len(code) and code[end : end + 1] in "\r\n":
            end += 2 if code[end : end + 2] == "\r\n" else 1
        gap = code[prev:head.start()].splitlines(keepends=True)
        cut = len(gap)
        while cut > 0:
            stripped = gap[cut - 1].strip()
            if stripped == "" or stripped.startswith("//") or stripped.startswith("&"):
                cut -= 1
                continue
            break
        preamble.append("".join(gap[:cut]))
        body = "".join(gap[cut:]) + code[head.start() : end]
        spans.append((head.group(1), body.strip("\n")))
        prev = end
    return "".join(preamble).strip("\n"), spans


def procedure_role(body, registers):
    mentioned = set(REG_MENTION.findall(body))
    ours = mentioned & set(registers)
    foreign = mentioned - set(registers)
    if ours:
        return "keep"
    if foreign or ACCOUNT_MARK.search(body):
        return "drop"
    return "neutral"


def strip_calls(body, names):
    if not names:
        return body
    call = re.compile(
        r"^[ \t]*(?:" + "|".join(re.escape(name) for name in names) + r")\s*\(.*\)\s*;?\s*$",
        re.M,
    )
    return call.sub("", body)


def has_statements(body):
    inner = re.sub(r"(?im)^[ \t]*(?:Процедура|Функция)\b[^\n]*", "", body, count=1)
    inner = PROC_END.sub("", inner)
    inner = re.sub(r"(?m)^[ \t]*(?://.*)?$", "", inner)
    return bool(inner.strip())


def filter_movements(props, registers):
    if not props or not registers:
        return props
    lines = []
    known = set(registers)
    for line in props.splitlines():
        stripped = line.strip()
        if stripped.startswith("- Движения:") or stripped.startswith("Движения:"):
            prefix, _, names = line.partition(":")
            parts = [part.strip() for part in names.split(",") if part.strip()]
            kept = [part for part in parts if part in known]
            if not kept:
                continue
            line = f"{prefix}: " + ", ".join(kept)
        lines.append(line)
    return "\n".join(lines).strip()


def slice_for_section(code, registers):
    if not code:
        return code
    preamble, spans = procedure_spans(code)
    if not spans:
        if not registers and (REG_MENTION.search(code) or ACCOUNT_MARK.search(code)):
            return None
        return code if writes_section(code, registers) else None
    dropped = [name for name, body in spans if procedure_role(body, registers) == "drop"]
    pieces = []
    kept_procedure = False
    if preamble.strip():
        pieces.append(preamble.strip("\n"))
    for name, body in spans:
        role = procedure_role(body, registers)
        if role == "drop":
            continue
        if role == "neutral":
            body = strip_calls(body, dropped).strip("\n")
            if not has_statements(body):
                continue
        kept_procedure = True
        pieces.append(body.strip("\n"))
    if not kept_procedure:
        return None
    return "\n\n".join(pieces) + "\n"


def posting_handlers(dump_path, documents):
    folder = ROOT / dump_path / "EventSubscriptions"
    if not folder.is_dir():
        return []
    base = dump_path[4:] if dump_path.startswith("src/") else dump_path
    found = []
    seen = set()
    for path in sorted(folder.glob("*.xml")):
        try:
            root = ET.parse(path).getroot()
        except ET.ParseError:
            continue
        sources = []
        handler = ""
        for node in root.iter():
            if tag_name(node) == "Handler" and node.text and node.text.strip():
                handler = node.text.strip()
            if node.text and node.text.strip().startswith("cfg:DocumentObject."):
                sources.append(node.text.strip().rsplit(".", 1)[-1])
        if not handler.startswith("CommonModule."):
            continue
        used = [name for name in sources if name in documents]
        if not used:
            continue
        module = handler.split(".")[1]
        rel = f"{base}/CommonModules/{module}/Ext/Module.bsl"
        if rel in seen:
            continue
        seen.add(rel)
        docs = ", ".join(used)
        found.append((rel, f"Подписка на проведение для документов: {docs}."))
    return found


def kind_of(name):
    if name.startswith("Отчёт") or name.startswith("Отчет"):
        return "report"
    if name.startswith("Документ"):
        return "doc"
    if name.startswith("Регистр") or name.startswith("План"):
        return "reg"
    if name.startswith("Справочник") or name.startswith("Перечисление"):
        return "cat"
    return "other"


def download_button(href):
    return f"[Скачать решение .dt]({href}){{ .md-button }}"


def catalog_brief(text):
    text = re.sub(r"\s+", " ", text).strip()
    if not text:
        return ""
    if len(text) <= 180:
        return text
    dot = text.find(". ")
    if dot >= 4:
        return text[: dot + 1]
    return text


def render_task(parsed, title, type_key, type_href, ticket_href, dump_path, extra=False, brief="", dump_href="", configurator=""):
    how = result_how(parsed)
    theme = theme_of(parsed["how"] or how, title)
    grouped = {"doc": [], "reg": [], "cat": [], "report": [], "other": []}
    prepared = []
    for name, body in parsed["objects"]:
        name = russianize_title(name)
        if is_uuid(name):
            continue
        props, codes = split_body(body)
        props = russianize(props)
        if props.strip() == "Файл метаданных не найден." and not codes:
            continue
        grouped[kind_of(name)].append(name)
        prepared.append((name, props, codes))

    parts = [f"# {title}", ""]
    if dump_href:
        parts += [download_button(dump_href), ""]
    if extra:
        parts += ["Дополнительная задача, не входит в 16 билетов.", ""]
    if brief:
        parts += ["## Задача", "", brief, ""]
    if parsed["book"]:
        parts += [parsed["book"], ""]
    links = []
    if ticket_href:
        links.append(f"[Состав билета]({ticket_href})")
    links.append(f"[Все задачи этого типа]({type_href})")
    parts += [" · ".join(links), ""]
    for line in parsed["preamble"]:
        parts += [line, ""]
    if parsed["pdf_missing"]:
        parts += [
            "Описания этого раздела в PDF нет. Страница собрана по выгрузке конфигурации.",
            "",
        ]
    if configurator:
        parts += [configurator, ""]

    parts += ["## Тема", "", theme, ""]
    parts += ["## Что должно получиться", ""]
    if how:
        parts += [how, ""]
    else:
        parts += [
            "Краткого разбора в файле решений нет. Ниже состав конфигурации, на котором держится раздел.",
            "",
        ]

    labels = [
        ("doc", "Документы"),
        ("reg", "Регистры и планы"),
        ("cat", "Справочники и перечисления"),
        ("report", "Отчёты"),
        ("other", "Прочее"),
    ]
    parts += ["## Объекты", ""]
    any_obj = False
    for key, label in labels:
        names = grouped[key]
        if not names:
            continue
        any_obj = True
        parts.append(f"**{label}:** " + ", ".join(names) + "  ")
    if not any_obj:
        parts.append("В выгрузке у раздела нет собственных объектов.")
    parts.append("")

    registers = section_registers(grouped["reg"])
    documents = [name[len("Документ "):] for name in grouped["doc"] if name.startswith("Документ ")]
    order_blocks = []
    code_blocks = []
    report_blocks = []
    shown = set()
    for rel, note in posting_handlers(dump_path, set(documents)):
        source = slice_for_section(load_module(rel), registers)
        if not source:
            continue
        shown.add(rel)
        caption = module_caption(rel)
        code_blocks.append(f"{note}\n\n### {caption}\n\n{fence_bsl(source)}\n")
    for name, props, codes in prepared:
        if props:
            order_blocks.append(detail(name, filter_movements(props, registers)))
        for code_title, fence in codes:
            rel = module_rel(code_title)
            source = load_module(rel) if rel else None
            if source is not None:
                source = slice_for_section(source, registers)
            if rel and source is None:
                continue
            if rel and rel in shown:
                continue
            if rel:
                shown.add(rel)
            caption = module_caption(rel) if rel else russianize(code_title)
            block = fence_bsl(source) if source else fence
            code_blocks.append(f"### {caption}\n\n{block}\n")
        if kind_of(name) == "report":
            report_blocks.append(describe_report(dump_path, name))

    if order_blocks:
        parts += ["## Порядок в конфигураторе", "", "Свойства объектов. Блок раскрывается по имени.", ""]
        parts.extend(order_blocks)
    if code_blocks:
        parts += [f"## {CODE_HEADING[type_key]}", ""]
        parts.extend(code_blocks)
    if report_blocks:
        parts += ["## Отчёт", ""]
        parts.extend(report_blocks)
    return "\n".join(parts).rstrip() + "\n"


def book_pair(book):
    match = re.search(r"задаче (\d+\.\d+), рядом (\d+\.\d+)", book)
    if not match:
        return "—", "—"
    return match.group(1), match.group(2)


def cell(text):
    return text.replace("|", "\\|").replace("\n", " ")


def main():
    tasks = []
    for number in range(1, 17):
        folder = NOTES / "bilety" / f"bilet-{number:02d}"
        present = []
        for filename, type_key, label, type_slug in SECTIONS:
            path = folder / filename
            if not path.exists():
                continue
            parsed = parse_note(path.read_text(encoding="utf-8"))
            present.append((filename, type_key, label, type_slug, parsed))
        ticket_dir = DOCS / "bilety" / f"bilet-{number:02d}"
        ticket_dir.mkdir(parents=True, exist_ok=True)
        rows = []
        for filename, type_key, label, type_slug, parsed in present:
            page = ticket_dir / filename
            configurator = ""
            if page.exists():
                configurator = extract_configurator(page.read_text(encoding="utf-8"))
            body = render_task(
                parsed,
                f"Билет {number}. {label}",
                type_key,
                f"../../{type_slug}/index.md",
                "index.md",
                f"src/bilety/bilet-{number:02d}",
                brief=brief_for(f"bilet-{number:02d}/{filename}"),
                configurator=configurator,
            )
            page.write_text(body, encoding="utf-8")
            primary, second = book_pair(parsed["book"])
            theme = theme_of(parsed["how"], label)
            rows.append((label, filename, primary, second, theme))
            tasks.append(
                {
                    "where": f"Билет {number}",
                    "href": f"../bilety/bilet-{number:02d}/{filename}",
                    "type_key": type_key,
                    "label": label,
                    "primary": primary,
                    "second": second,
                    "theme": theme,
                    "extra": False,
                }
            )
        lines = [
            f"# Билет {number}",
            "",
            download_button(f"../../dt/bilet-{number:02d}.dt"),
            "",
            "Четыре раздела билета. В начале раздела кратко сказано, что требуется.",
            "",
        ]
        if number == 14:
            lines += [
                "В оглавлении файла билетов четвёртый раздел назван бизнес-процессом. В условии и в выгрузке это управляемые формы.",
                "",
            ]
        lines += ["| Раздел | Сборник 2022 | О чём решение |", "| --- | --- | --- |"]
        for label, filename, primary, second, theme in rows:
            lines.append(
                f"| [{label}]({filename}) | {primary}, рядом {second} | {cell(theme)} |"
            )
        lines.append("")
        (ticket_dir / "index.md").write_text("\n".join(lines), encoding="utf-8")

    extra_dir = DOCS / "dopolnitelnye"
    extra_dir.mkdir(parents=True, exist_ok=True)
    for folder_id, type_key, theme_name, filename in EXTRAS:
        note = NOTES / "dopolnitelnye" / folder_id / filename
        parsed = parse_note(note.read_text(encoding="utf-8"))
        label = BY_FILE[filename][1]
        type_slug = BY_FILE[filename][2]
        page_name = f"{folder_id}.md"
        extra_page = extra_dir / page_name
        configurator = ""
        if extra_page.exists():
            configurator = extract_configurator(extra_page.read_text(encoding="utf-8"))
        body = render_task(
            parsed,
            f"Дополнительно. {theme_name}",
            type_key,
            f"../{type_slug}/index.md",
            "",
            f"src/dopolnitelnye/{folder_id}",
            extra=True,
            brief=brief_for(f"extra/{folder_id}"),
            dump_href=f"../dt/{folder_id}.dt",
            configurator=configurator,
        )
        extra_page.write_text(body, encoding="utf-8")
        primary, second = book_pair(parsed["book"])
        tasks.append(
            {
                "where": theme_name,
                "href": f"../dopolnitelnye/{page_name}",
                "type_key": type_key,
                "label": label,
                "primary": primary,
                "second": second,
                "theme": theme_of(parsed["how"], theme_name),
                "extra": True,
            }
        )

    for type_key, lead in TYPE_LEAD.items():
        slug = next(item[3] for item in SECTIONS if item[1] == type_key)
        label = next(item[2] for item in SECTIONS if item[1] == type_key)
        chosen = [item for item in tasks if item["type_key"] == type_key]
        lines = [f"# {label}", "", lead, "", "Дополнительные задачи отмечены в первой колонке.", ""]
        lines += ["| Где | Сборник 2022 | О чём решение |", "| --- | --- | --- |"]
        for item in chosen:
            where = item["where"]
            if item["extra"]:
                where = f"Дополнительно, {where}"
            lines.append(
                f"| [{where}]({item['href']}) | {item['primary']}, рядом {item['second']} | {cell(item['theme'])} |"
            )
        lines.append("")
        (DOCS / slug / "index.md").write_text("\n".join(lines), encoding="utf-8")

    ticket_lines = [
        "# Билеты",
        "",
        "Шестнадцать билетов. У каждого четыре раздела, четвёртый — либо бизнес-процесс, либо управляемые формы.",
        "",
    ]
    for number in range(1, 17):
        folder = NOTES / "bilety" / f"bilet-{number:02d}"
        ticket_lines += [
            '<div class="ticket-card" markdown="1">',
            "",
            f"## Билет {number}",
            "",
            download_button(f"../dt/bilet-{number:02d}.dt"),
            "",
            f"- [Состав билета](bilet-{number:02d}/index.md)",
        ]
        for filename, _, label, _ in SECTIONS:
            if (folder / filename).exists():
                ticket_lines.append(f"- [{label}](bilet-{number:02d}/{filename})")
        ticket_lines += ["", "</div>", ""]
    (DOCS / "bilety" / "index.md").write_text("\n".join(ticket_lines), encoding="utf-8")

    extra_lines = [
        "# Дополнительные задачи",
        "",
        "Задачи вне шестнадцати билетов. В списках по типу они стоят вместе со своими разделами и помечены как дополнительные.",
        "",
    ]
    for folder_id, type_key, theme_name, filename in EXTRAS:
        label = BY_FILE[filename][1]
        extra_lines.append(f"- [{theme_name}]({folder_id}.md), {label}")
    extra_lines.append("")
    (extra_dir / "index.md").write_text("\n".join(extra_lines), encoding="utf-8")

    catalog = [
        "# Выгрузки",
        "",
        "Решённые информационные базы билетов и дополнительных задач. У каждого билета одна выгрузка на все разделы.",
        "",
        "## Билеты",
        "",
    ]
    for number in range(1, 17):
        folder = NOTES / "bilety" / f"bilet-{number:02d}"
        catalog += [
            '<div class="catalog-card" markdown="1">',
            "",
            f"## Билет {number}",
            "",
            download_button(f"dt/bilet-{number:02d}.dt"),
            "",
        ]
        for filename, _, label, _ in SECTIONS:
            if not (folder / filename).exists():
                continue
            brief = catalog_brief(brief_for(f"bilet-{number:02d}/{filename}"))
            catalog.append(f"- **{label}.** {brief}".rstrip())
        catalog += ["", "</div>", ""]
    catalog += ["## Дополнительные задачи", ""]
    for folder_id, _, theme_name, filename in EXTRAS:
        label = BY_FILE[filename][1]
        brief = catalog_brief(brief_for(f"extra/{folder_id}"))
        catalog += [
            '<div class="catalog-card" markdown="1">',
            "",
            f"## {theme_name}",
            "",
            download_button(f"dt/{folder_id}.dt"),
            "",
            f"- **{label}.** {brief}".rstrip(),
            "",
            "</div>",
            "",
        ]
    (DOCS / "vygruzki.md").write_text("\n".join(catalog), encoding="utf-8")

    nav = ["nav:"]
    nav.append("  - Главная: index.md")
    nav.append("  - Билеты:")
    nav.append("      - Все билеты: bilety/index.md")
    for number in range(1, 17):
        nav.append(f"      - Билет {number}:")
        nav.append(f"          - Состав: bilety/bilet-{number:02d}/index.md")
        folder = NOTES / "bilety" / f"bilet-{number:02d}"
        for filename, _, label, _ in SECTIONS:
            if (folder / filename).exists():
                nav.append(f"          - {label}: bilety/bilet-{number:02d}/{filename}")
    if (DOCS / "telegram" / "index.md").exists():
        nav.append("  - Билеты из Telegram: telegram/index.md")
    nav.append("  - Выгрузки: vygruzki.md")
    nav.append("  - Разделы:")
    for _, _, label, slug in SECTIONS:
        nav.append(f"      - {label}: {slug}/index.md")
    nav.append("  - Дополнительные:")
    nav.append("      - Список: dopolnitelnye/index.md")
    for folder_id, _, theme_name, _ in EXTRAS:
        nav.append(f"      - {theme_name}: dopolnitelnye/{folder_id}.md")
    nav.append("  - Шаблон задачи: shablon.md")
    nav.append("")

    config = (ROOT / "mkdocs.yml").read_text(encoding="utf-8")
    match = re.search(r"(?m)^nav:\s*$", config)
    if not match:
        raise SystemExit("mkdocs.yml: top-level nav: not found")
    head = config[: match.start()]
    if "navigation.tabs" not in head:
        head = head.replace(
            "    - navigation.expand\n",
            "    - navigation.expand\n    - navigation.tabs\n",
        )
    (ROOT / "mkdocs.yml").write_text(head + "\n".join(nav), encoding="utf-8")
    print("pages", len(tasks))


if __name__ == "__main__":
    main()
