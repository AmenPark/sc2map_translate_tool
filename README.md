# Sc2Map, Sc2Mod file Localize (from Eng) help tool
python tool for translation.

# Language
availables : "deDE", "esES", "esMX", "frFR", "itIT", "koKR", "plPL", "ptBR", "ruRU", "zhCN", "zhTW"
Please refer to the language settings of Galaxy Editor.

# Use example
## init
```
localizer = Sc2LocalizerFromEng("koKR") 
```

## add_translate_dictionary
```
localizer.add_translate_dictionary(r"c\download\example\directory\mymap.SC2Map")
```
- add the translation information from sc2map or sc2mod file. Localized-language gamestrings.txt file.
- ex) param/value/123=abcde /// 가나다라마 -> abcde will be 가나다라마
- Dictionaries only work if the words are spelled exactly the same.

## add_translate_dictionary_from_txt
```
localizer.add_translate_dictionary_from_txt(r"c\download\example\directory\informations.txt")
```
- same with add_translate_dictionary but txtfile.
- only works in {key}={Local Word}///{Eng Word}

## translate_game_string
```
localizer.translate_game_string(f"{FILE}",f"{outputFile}" [, encoding, marker])
```
- File must be SC2Map or SC2Mod file.
- localize FILE enUS gamestring.txt with dictionary
- If the string is not in the dictionary, it will shown as original eng string with marker

## translate_game_string_txt
```
localizer.translate_game_string_txt(f"{FILE}",f"{outputFile}" [, encoding, marker])
```
- same with translate_game_string but FILE is txt format.

## sep_user_data_type, sep_user_data_type_xml
```
meta = {
    "RogueTalents": {"Name": False, "Type": True},
    "RogueClasses": {"Name": True, "Flavour Text": False},
    "RogueAchievements": {"Name": True}
}
localizer.sep_user_data_type(file, changed_meta=meta, output="result.xml")
```
- create output xml file.
- UserData.xml file is the target.
- Some UserData have String Field but shown in screen with StringToText Trigger.
- changed_meta
  - key: name of the UserData_dataclass.
  - value :
    - key : field of UserData. Type is String.
    - value : True -> create new field that exactly same but Text type
    - value : False -> create Text field and remove the original String Field.
- created text field changes UserData/{UserDataName}/{instance_id}_{original_field_name}
-  need to use create_txt method and add it to localized gamestring file.

## create_txt
```
localizer.create_txt(output_file_name[, mode="w"])
```
- mode should be "w" or "a". write or add.
- this method create text file.
- text file contains the information that sep_user_data_type method create new texts.
- new xml file only contains key information. this method will makes the key-value paired enUS gamestring.
