import os

import mpyq
import xmltodict


class Sc2LocalizerFromEng:
    _valid_lang = {"deDE", "esES", "esMX", "frFR", "itIT", "koKR", "plPL", "ptBR", "ruRU", "zhCN", "zhTW"}
    _GameString_file = r".SC2Data\LocalizedData\GameStrings.txt"
    _enUS = "enUS"
    _UserDataXML = r"Base.SC2Data\GameData\UserData.xml"

    def __init__(self, lang: str):
        if lang not in self._valid_lang:
            raise ValueError(f"invalid Language. must be one of the {sorted(self._valid_lang)}")
        self._lang = lang
        self._translate_dic = {}
        self._string_to_text = {}

    def add_dictionary(self, end_wd: str, lang_wd: str):
        self._translate_dic[end_wd.lower()] = lang_wd

    @staticmethod
    def _is_valid_file(file_path, extensions):
        if not os.path.isfile(file_path):
            raise FileNotFoundError(f"File Not founded: {file_path}. Please check the file and path is exists")
        if file_path.split(".")[-1] not in extensions:
            raise FileNotFoundError(f"File Must be f{extensions} file. Not {file_path.split('.')[-1]}")

    def translate_dic_clear(self):
        self._translate_dic = {}

    @classmethod
    def extract_txt(cls, file_path: str, lang: str, output: str):
        cls._is_valid_file(file_path, ["SC2Map", "SC2Mod"])
        if lang not in cls._valid_lang and lang != cls._enUS:
            raise ValueError("invalid Language.")
        archive = mpyq.MPQArchive(file_path)
        data = archive.read_file(lang + cls._GameString_file).decode("utf-8", errors="ignore").split("\n")
        with open(output, "w", encoding="utf-8") as f:
            for d in data:
                if d.strip():
                    f.write("[LocalizedData/GameStrings.txt]")
                    f.write(d)

    def add_translate_dictionary_with_both_lang(self, file_path: str):
        self._is_valid_file(file_path, ["SC2Map", "SC2Mod"])
        archive = mpyq.MPQArchive(file_path)
        eng_data = archive.read_file(self._enUS + self._GameString_file).decode("utf-8", errors="ignore").split("\n")
        lang_data = archive.read_file(self._lang + self._GameString_file).decode("utf-8", errors="ignore").split("\n")
        d = {}
        for row in lang_data:
            pos = row.find("=")
            key = row[:pos]
            val = row[pos + 1:].strip()
            if "///" in val:
                val = val[:val.find("///")]
            d[key] = val
        for row in eng_data:
            pos = row.find("=")
            key = row[:pos]
            val = row[pos + 1:].strip()
            if (d.get(key, val) != val) and (val != ""):
                self._translate_dic[val.lower()] = d[key].strip()

    def add_translate_dictionary(self, file_path: str):
        self._is_valid_file(file_path, ["SC2Map", "SC2Mod"])
        archive = mpyq.MPQArchive(file_path)
        datas = archive.read_file(self._lang + self._GameString_file).decode("utf-8", errors="ignore").split("\n")
        for d in datas:
            tg = d[d.find("=") + 1:].strip()
            if not tg:
                continue
            try:
                wd_lang, wd_en = tg.split("///")
            except:
                continue
            if not any(ch.isalpha() for ch in wd_en):
                continue
            self._translate_dic[wd_en.strip().lower()] = wd_lang.strip()

    def add_translate_dictionary_from_txt(self, file_path: str, encoding="utf-8"):
        self._is_valid_file(file_path, ["txt"])
        with open(file_path, "r", encoding=encoding) as f:
            for l in f.readlines():
                l = l.strip()
                p = l.find("=")
                value = l[p + 1:]
                if not value:
                    continue

                r = value.split("///")
                if len(r) == 2:
                    wd_lang, wd_en = r
                    if not any(ch.isalpha() for ch in wd_en):
                        continue
                    self._translate_dic[wd_en.strip().lower()] = wd_lang.strip()

    def translate_game_string(self, file_path: str, output: str, encoding="utf-8", marker="`````` to do ``````"):
        self._is_valid_file(file_path, ["SC2Map", "SC2Mod"])
        archive = mpyq.MPQArchive(file_path)
        datas = archive.read_file(self._enUS + self._GameString_file).decode("utf-8", errors="ignore").split("\n")

        with open(output, "w", encoding=encoding) as f:
            for d in datas:
                d.strip()
                pos = d.find("=") + 1
                key = d[:pos]
                if not key.strip():
                    continue
                val = d[pos:]
                f.write(
                    f"[LocalizedData/GameStrings.txt]{key}{self._translate_dic.get(val.lower().strip(), val.strip() + marker)}\n")

    def translate_game_string_txt(self, file_path: str, output: str, encoding="utf-8", marker="`````` to do ``````"):
        self._is_valid_file(file_path, ["txt"])
        with open(file_path, "r", encoding=encoding) as f:
            datas = f.readlines()
        with open(output, "w", encoding=encoding) as f:
            for d in datas:
                d.strip()
                pos = d.find("=") + 1
                key = d[:pos]
                val = d[pos:]

                f.write(
                    f"[LocalizedData/GameStrings.txt]{key}{self._translate_dic.get(val.lower().strip(), val.strip() + marker)}\n")

    def sep_user_data_type(self, file_path: str, *, changed_meta: dict, output: str):
        self._is_valid_file(file_path, ["SC2Map", "SC2Mod"])
        archive = mpyq.MPQArchive(file_path)
        xml = archive.read_file(self._UserDataXML).decode("utf-8", errors="ignore")
        self._sep_user_data_type_string_to_text(xml, changed_meta=changed_meta, output=output)

    def sep_user_data_type_xml(self, file_path: str, *, changed_meta: dict, output: str):
        self._is_valid_file(file_path, ["xml"])
        with open(file_path, 'r', encoding="utf-8") as f:
            xml = f.read()
        self._sep_user_data_type_string_to_text(xml, changed_meta=changed_meta, output=output)

    def _sep_user_data_type_string_to_text(self, xml: str, *, changed_meta: dict, output: str):
        xml_dic = xmltodict.parse(xml)
        datas = xml_dic["Catalog"]["CUser"]
        for d in datas:
            did = d["@id"]
            if not (now_meta := changed_meta.get(did, "")):
                continue
            new_fields = []
            for f in d["Fields"]:
                fid = f["@Id"]
                if now_meta.get(fid, True):
                    new_fields.append(f)
                if fid in now_meta:
                    new_field = {"@Id": fid + "__Text", "@Type": "Text"}
                    if not now_meta[fid]:
                        if "@EditorColumn" in f:
                            new_field["@EditorColumn"] = f["@EditorColumn"]
                    new_fields.append(new_field)
            d["Fields"] = new_fields
            for instance in d["Instances"]:
                if instance.get("@Id", "[Default]") == "[Default]":
                    continue
                strings = instance["String"]
                if type(strings) == dict:
                    strings = [strings]
                new_strings = []
                texts = instance.get("Text", [])
                if type(texts) == dict:
                    texts = [texts]
                for s in strings:
                    sid = s["Field"]["@Id"]
                    if now_meta.get(sid, True):
                        new_strings.append(s)
                    if sid in now_meta:
                        text = {k: v for k, v in s.items()}
                        text["@Text"] = f"UserData/{did}/{s['@String']}_{sid}"
                        self._string_to_text[text["@Text"]] = s['@String']
                        del text["@String"]
                        text["Field"]["@Id"] = text["Field"]["@Id"] + "__Text"
                        texts.append(text)
                if len(new_strings):
                    if len(new_strings) == 1:
                        instance["String"] = new_strings[0]
                    else:
                        instance["String"] = new_strings
                else:
                    del instance["String"]
                if len(texts):
                    if len(texts) == 1:
                        instance["Text"] = texts[0]
                    else:
                        instance["Text"] = texts

        output_xml = xmltodict.unparse(xml_dic, short_empty_elements=True, pretty=True)
        with open(output, "w", encoding="utf-8") as f:
            f.write(output_xml)

    def create_txt(self, output: str, *, mode: str = "w"):
        assert mode in "wa"
        with open(output, mode=mode, encoding="utf-8") as f:
            for k, v in self._string_to_text.items():
                f.write(f"{k}={v}\n")

    def print_translate_dic(self):
        print(self._translate_dic)
