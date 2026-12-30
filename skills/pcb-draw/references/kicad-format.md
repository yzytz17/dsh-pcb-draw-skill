# KiCad `.kicad_pcb` 閺夋寧鏋冩禒?S-expression 鐠囶厽纭堕崣鍌濃偓鍐跨礄闂堛垹鎮滅粙瀣碍閻㈢喐鍨氶崳顭掔礆

> 閻╊喗鐖ｇ拠鏄忊偓鍜冪窗閸愭瑤鍞惍?*闁劕鐡ч懞鍌滄晸閹?* `.kicad_pcb` 閻ㄥ嫬绱戦崣鎴ｂ偓鍛偓?> 缂傛牕鍟撻弮銉︽埂閿?026-12-09閵嗗倻绮ㄧ拋鍝勫弿闁劎绮伴崙杞扮贩閹诡噯绱癭閺嶉攱婀伴弬鍥︽:鐞涘苯褰縛 閹?dev-docs URL閵?> 閸戔剝婀懗鎴掔矤閺堫剙婀撮弽閿嬫拱閹存牕鐣奸弬瑙勬瀮濡楋絿鈥樼拋銈囨畱閿涘奔绔村瀣晸閵嗗本婀涵顔款吇閵嗗稄绱濇稉宥呬粵閹恒劍绁撮妴?
---

## 0. 娓氭繃宓佸〒鍛礋娑撳孩婀伴張娲崣鐠囦焦澧滃▓?
### 0.1 閺堫剙婀撮弽閿嬫拱閿涘湠iCad 10 閻喎鐤勬潏鎾冲毉閿?
閹碘偓閺?CH32 閺嶉攱婀版径鎾劥鐎瑰苯鍙忔稉鈧懛杈剧窗

```
1: (kicad_pcb
2: 	(version 20260206)
3: 	(generator "pcbnew")
4: 	(generator_version "10.0")
```
娓氭繃宓侀敍姝欳H32V203F6P6-R0.kicad_pcb:1-4`閿涙稑鍙炬担?15 娑?CH32 閺嶉攱婀伴崥灞艰礋 `20260206` / `10.0`閿涘牆鍑￠柅鎰嚋閺嶇顕弬鍥︽婢惰揪绱氶妴?
| 缁犫偓缁?| 鐠侯垰绶為敍鍫濇綆娴ｅ秳绨?`D:\DSH PCB\sdk\ch32v20x\EVT\PUB\SCHPCB\`閿?| 鐞涘本鏆?| 闁炬粌鐪?|
|---|---|---|---|
| F6P6 | `CH32V203F6P6-R0\CH32V203F6P6-R0.kicad_pcb`閿涘牅瀵岄弽閿嬫拱閿?| 16017 | 2 |
| C8T6-R1 | `CH32V203C8T6-R1\CH32V203C8T6-R1.kicad_pcb` | 47383 | 2 |
| V208C | `CH32F&V208C-R0\CH32F&V208C-R0.kicad_pcb` | 39159 | 2 |
| F8U6 | `CH32V203F8U6-R0\CH32V203F8U6-R0.kicad_pcb` | 閳?| 2 |
| 閸忔湹缍?12 娑?| `CH32V203x-R*` / `CH32V20xG8-R0` | 閳?| 2 |

**16 娑擃亝鐗遍張顒€鍙忛柈銊︽Ц 2 鐏炲倹婢?*閿涘牆褰ч張?`F.Cu` 娑?`B.Cu`閿涘鈧倸娲滃?4 鐏炲倷浜掓稉濠勬畱鐏炲倸褰块崣鏍р偓鐓庣箑妞よ崵鏁ゆ潏鍛И鐠囦焦宓侀敍娆縤Cad 9.0.9 鐎规ɑ鏌熺€瑰顥婇懛顏勭敨閻?demo 瀹搞儳鈻奸敍鍫ｎ潌 0.2閿涘鈧?
### 0.2 鐎靛湱鍙庨弬鍥︽閿涘牓娼張顑挎崲閸斺剝鐗遍張顒婄礉娴犲懐鏁ゆ禍搴に夋?4 鐏?閸樼喓鏁撻弽鐓庣础鐠囦焦宓侀敍?
| 缁犫偓缁?| 鐠侯垰绶?| 閻楀牊婀?| 閻劑鈧?|
|---|---|---|---|
| tinytapeout | `D:\KiCad\share\kicad\demos\tiny_tapeout\tinytapeout-demo.kicad_pcb` | `20241229` / `9.0` | 4 鐏炲倹婢?layers 濞?|
| vme-wren | `D:\KiCad\share\kicad\demos\vme-wren\vme-wren.kicad_pcb` | `20241229` | 12 鐏炲倹婢?layers 濞?|
| StickHub | `D:\KiCad\share\kicad\demos\StickHub\StickHub.kicad_pcb` | `20241229` | 閸樼喓鏁撶€圭偘缍嬫繅顐㈠帠 zone閵嗕箍9 via |
| test_pads | `D:\KiCad\share\kicad\demos\test_pads_inside_pads\test_pads_inside_pads.kicad_pcb` | `20241229` | v9 `(net N "閸氬秶袨")` 閸愭瑦纭?|
| EuroCard | `D:\KiCad\share\kicad\template\EuroCard160mmX100mm\EuroCard160mmX100mm.kicad_pcb` | `20241229` | 閸樼喓鏁?footprint / keepout zone |
| custom_pads | `D:\KiCad\share\kicad\demos\custom_pads_test\custom_pads_test.kicad_pcb` | `20241229` | `smd circle` 閻掑﹦娲?|

### 0.3 閺堫剚婧€鐎圭偞绁撮悳顖氼暔閿涘牏鏁ゆ禍搴ㄧ崣鐠囦胶顑?10 閼哄倷绗岀粭?7 閼哄偊绱?
- `D:\KiCad\bin\kicad-cli.exe` 閻楀牊婀?**9.0.9**閿涘潉kicad-cli version` 鏉堟挸鍤?`9.0.9`閿涘鈧?- 鐎圭偞绁撮崝銊ょ稊閿涙瓪pcb export svg` / `pcb export gerber` / `pcb drc --severity-all`閵?- 缂佹捁顔戦敍姘拱閺?*濞屸剝婀?* KiCad 10閿涘本澧嶆禒?`(version 20260206)` 閻ㄥ嫭鏋冩禒鑸垫￥濞夋洖婀張顒佹簚鐞氼偉袙閺嬫劕娅掗崝鐘烘祰閿涘牐顫?9.3 閻ㄥ嫬顕悡褍鐤勬宀嬬礆閵嗗倸鍤掗弽鍥ㄦ暈閵嗗苯鐤勫ù瀣ㄢ偓宥囨畱缂佹捁顔戦柈鑺ユ降閼?9.0.9閵?
### 0.4 鐎规ɑ鏌熼弬鍥ㄣ€傞敍鍧塭v-docs閿?
- 閺夋寧鏋冩禒鑸电壐瀵骏绱?https://dev-docs.kicad.org/en/file-formats/sexpr-pcb/>
- 闁氨鏁?S-expression閿涘牆鎯堥崸鎰垼/鐏?閻掑﹦娲?zone 鐎规矮绠熼敍澶涚窗<https://dev-docs.kicad.org/en/file-formats/sexpr-intro/>

閳跨媴绗?**闁插秷顩﹂幓鎰板晪**閿涙瓰ev-docs 閻ㄥ嫭婢橀弬鍥︽妞ょ绱欐い浣冨壖 `Last Modified 2025-02-22`閿涘鍞寸€归€涚矝閸嬫粎鏆€閸?**KiCad 6 閺冩湹鍞?*閿涘潉net_class`閵嗕梗(tstamp ...)`閵嗕梗(module ...)`閵嗕梗(width ...)` 閼板矂娼?`(stroke ...)`閿涘绱?*娑?KiCad 10 鐎圭偤妾潏鎾冲毉娑撳秳绔撮懛?*閵嗗倹婀伴崷鐗堢壉閺堫兛璐熼崙鍡礉閺傚洦銆傞崣顏冪稊娑撴亽鈧苯鐡у▓浣冾嚔娑斿鈧秶娈戦弶鍐ㄢ枆鐟欙綁鍣撮敍灞界摟濞?*閸愭瑦纭?*娴犮儲鐗遍張顑胯礋閸戝棎鈧倸鍤掗弰顖氬暱缁愪礁顦╅敍灞炬拱閺傚洭鍏橀弰鎯х础閺嶅洤鍤妴?
---

## 1. 閺傚洣娆㈡銊︾仸娑撳酣銆婄仦鍌涱唽妞ゅ搫绨?
### 1.1 鐎圭偞绁存い鍝勭碍閿涘牅绗佹禒鑺ョ壉閺堫剙鎮囬懛顏嗗缁斿绮虹拋锟犮€婄仦?`\t(token` 閻ㄥ嫬鍤悳浼淬€庢惔蹇ョ礆

| 妞ゅ搫绨?| F6P6 | C8T6-R1 | V208W |
|---|---|---|---|
| 1 | `version` | `version` | `version` |
| 2 | `generator` | `generator` | `generator` |
| 3 | `generator_version` | `generator_version` | `generator_version` |
| 4 | `general` | `general` | `general` |
| 5 | `paper` | `paper` | `paper` |
| 6 | `layers` | `layers` | `layers` |
| 7 | `setup` | `setup` | `setup` |
| 8 | 閳?| 閳?| `property "SHEETTOTAL" "0"` |
| 9 | `footprint`閿?9 娑擃亷绱?| `footprint` | `footprint` |
| 10 | `gr_line`(5065) | `gr_line`/`gr_circle`/`gr_arc` | `gr_poly`/`gr_rect`/`gr_line`/`gr_arc` |
| 11 | `gr_text_box`(5145) 閳?閺堫剚鐗遍張顒佹￥ `gr_text` | `gr_text`(22307) | `gr_text_box` |
| 12 | `segment` + `via` 娴溿倖娴?5733 鐠? | `segment`+`via` 娴溿倖娴?| `segment`+`via` 娴溿倖娴?|
| 13 | 閳?| 閳?| `arc`閿涘牐铔嬬痪鍨妇瀵嶇礆 |
| 14 | `zone`(12581閿涘苯鍙?6 娑? | `zone` | `zone` |
| 15 | `embedded_fonts no`(16016) | `embedded_fonts` | `embedded_fonts` |

**缂佹捁顔戦敍鍫濆讲閻╁瓨甯撮悡褎濡遍惃鍕€庢惔蹇ョ礆**閿?
```
(kicad_pcb
  (version 閳? (generator 閳? (generator_version 閳?
  (general 閳?
  (paper 閳?
  [title_block 閳ヮ泝
  (layers 閳?
  (setup 閳?
  [(property "KEY" "VALUE") 閳ヮ泝        ; 閺夎法楠囬懛顏勭暰娑斿鐫橀幀褝绱濋崣顖炩偓?  (footprint 閳?*                      ; 閸忋劑鍎寸亸浣筋棅
  (gr_line | gr_rect | gr_poly | gr_circle | gr_arc | gr_text | gr_text_box)*
  (segment | arc | via)*              ; 鐠ф壆鍤庣猾浼欑礉娑撳鈧懎褰叉禒缁樺壈缁屾寧褰?  (zone)*
  [(embedded_fonts no)]               ; v10 閺嶉攱婀伴柈鑺ユ箒閿涘奔缍呯純顔兼祼鐎规艾婀張鈧崥?)
```

娓氭繃宓侀敍姝欶6P6:1-16017` 閸忋劍鏋冩禒鍫曘€婄仦鍌氱碍閸掓绱盽C8T6-R1` / `V208W` 閸氬本纭剁紒鐔活吀閿涙矖F6P6:12581` 鐠ц渹璐?zone閿涙矖F6P6:16015-16017` 娑撶儤鏁圭亸鎾呯礄`\t)` 閸忔娊妫?zone 閸?`\t(embedded_fonts no)` 閸?`)` 閸忔娊妫撮弫瀛樻緲閿涘鈧繖(property "SHEETTOTAL" "0")` 鐟?`V208W:92-93`閵?
### 1.2 鐎规ɑ鏌熺€靛綊銆庢惔蹇曟畱鐞涖劏鍫?
> "The section order is not critical other than the header must be the first token. Some sections may be omitted."
> 閳ユ柡鈧?<https://dev-docs.kicad.org/en/file-formats/sexpr-pcb/>

閸楃绱?*鐟欙絾鐎介崳銊ょ瑝鐟曚焦鐪版い鍝勭碍**閿涘奔绲?KiCad 閼奉亜绻侀崘娆愭瀮娴犺埖妞傞幐澶夌瑐鐞涖劑銆庢惔蹇ョ幢閻㈢喐鍨氶崳銊у弾閹跺嫪绗傜悰銊ュ讲娣囨繆鐦?diff 楠炴彃鍣ｉ妴浣稿讲閻?KiCad 婢跺秴鍟撻懓灞肩瑝娴溠呮晸婢堆傜秴缁夋眹鈧?
### 1.3 婢舵挳鍎寸紒鍡氬Ν

- `(generator "pcbnew")`閿涙碍鏋冨锝嗘绾喛顩﹀Ч鍌滎儑娑撳鏌熼悽鐔稿灇閸?*娑撳秷顩?*閸愭帞鏁?`pcbnew`閿?  > "Third party scripts should not use `pcbnew` as the generator identifier."閿涘牆鎮?1.2 URL閿?  鐎圭偤妾弽閿嬫拱閸忋劑鍎撮崘?`"pcbnew"`閵嗗倸缂撶拋顔炬晸閹存劕娅掗崘?`(generator "my-tool")`閿涘畭generator_version` 閸愭瑨鍤滃杈╂畱閻楀牊婀伴崣鏋偓?- `(version 20260206)`閿涙瓛YYYMMDD 瑜般垹绱￠惃鍕┾偓灞剧壐瀵繒澧楅張顑锯偓宥忕礉娑撳秵妲告潪顖欐閻楀牊婀伴敍鍫ｎ潌缁?9 閼哄偊绱氶妴?- `(general ...)` 閸?v10 閸欘亝婀佹稉銈勯嚋鐎涙劙銆嶉敍姝?thickness 0.41116)` 娑?`(legacy_teardrops no)`閿涘潉F6P6:5-8`閿涘鈧繖thickness` 閸楁洑缍?mm閵?- `(paper "A4")`閿涘潉F6P6:9`閿涘绱遍崣顖滄暏 `"A0".."A5"`/`"A".."E"`閿涘本鍨?`(paper "User" 210.007 229.997)` 閼奉亜鐣炬稊澶婃槀鐎甸潻绱檂tinytapeout:9`閿涘鈧?- `title_block` 閸?16 娑擃亝鐗遍張顑胯厬**閸忋劑鍏樺▽鈩冩箒**閿涙矟emo 闁插苯鐡ㄩ崷顭掔礄`tinytapeout:10-18`閿涘绱濋弽鐓庣础 `(title_block (title 閳?(date 閳?(rev 閳?(company 閳?(comment 1 閳?)`閵?
---

## 2. 閸ф劖鐖ｉ妴浣稿礋娴ｅ秳绗岄弫鏉跨摟閺嶇厧绱?
### 2.1 閸楁洑缍?
- **閺傚洣娆㈤柌灞惧閺堝鏆辨惔?閸ф劖鐖ｆ稉鈧瀣Ц濮ｎ偆鑳岄敍鍧閿涘璇為悙瑙勬殶**閵?  > "All values are given in millimeters." 閳ユ柡鈧?<https://dev-docs.kicad.org/en/file-formats/sexpr-intro/>
- **閸愬懘鍎撮弫瀛樻殶閸楁洑缍呴弰?1 nm**閿涘苯宓?mm 閸婂吋娓舵径?6 娴ｅ秴鐨弫甯窗
  > "The minimum internal unit for printed circuit board and footprint files is one nanometer so there is maximum resolution of six decimal places or 0.000001 mm. Any precision beyond six places will be truncated." 閳ユ柡鈧?閸氬奔绗?URL 閵嗗瓓oard Coordinates閵嗗秷濡妴?- **缁備焦顒涢幐鍥ㄦ殶鐠佺増鏆熷▔?*閿?  > "Exponential floating point values are not used for readability purposes." 閳ユ柡鈧?閸氬奔绗?URL閵?- 鐎圭偞绁撮敍姘嚠 `F6P6` 閸忋劍鏋冮幍鈧張澶婄毈閺?token 缂佺喕顓哥亸蹇旀殶娴ｅ秵鏆熼敍?*閺堚偓婢堆勪紗婵?6 娴?*閿涘苯鍨庣敮鍐ц礋 1 娴?260 娑擃亗鈧? 娴?796閵? 娴?1374閵? 娴?2769閵? 娴?1893閵? 娴?24858閿涙稒妫?7 娴ｅ秳浜掓稉濞库偓浣规￥ `e` 鐠佺増鏆熷▔鏇樷偓鍌涚壉閺?6 娴ｅ秴鐨弫鎵畱妫ｆ牔閲滄笟瀣摍閺?`F6P6:53` `(aux_axis_origin 69.366095 150.0296)`閵?
**閻㈢喐鍨氶崳銊潐閸?*閿涙艾鍞撮柈銊ф暏閺佸瓨鏆?nm 鐎涙ê鍋嶉敍宀冪翻閸戠儤妞?`mm = nm / 1e6`閿涘本瀵滈妴灞炬付閻厾鐡戞禒宄板磩鏉╂稑鍩楅妴宥嗗ⅵ閸楀府绱欓崢缁樺竴鐏忛箖娈?0閿涘鈧倹鐗遍張顑胯厬閸氬奔绔撮弬鍥︽闁?`148.153495`閿? 娴ｅ稄绱氭稉?`112.8836`閿? 娴ｅ稄绱氶獮璺虹摠閿涘潉F6P6:95`閿涘绱濈拠浣规 KiCad 娑撳秷藟闂嗚翰鈧?
### 2.2 `(at X Y [鐟欐帒瀹砞)`

- 閺嶇厧绱￠敍姝?at X Y)` 閹?`(at X Y ANGLE)`閵?- 鐟欐帒瀹抽崡鏇氱秴閺?*鎼?*閿涘牅绗夐弰顖氬磩閸掑棔绠ｆ稉鈧惔锔肩幢閸椾礁鍨庢稊瀣╃鎼达箑褰ч悽銊ょ艾缁楋箑褰挎惔?`text`閿涘绱?  > "Symbol `text` ANGLEs are stored in tenth's of a degree. All other ANGLEs are stored in degrees."閿涘澃expr-intro閿涘osition Identifier 閼哄偊绱?- 閺嶉攱婀伴敍姝?at 148.153495 112.8836 90)`閿涘潉F6P6:95`閿涘苯鐨濈憗鍛鏉?90鎺抽敍澶堚偓涔?at 0 0 180)`閿涘潉C8T6-R1:877`閿涘瞼鍓ㄩ惄妯垮殰闊偅妫嗘潪顒婄礆閵嗕梗(at -0.84266 0.27909 90)`閿涘潉F6P6:947`閿涘本鏋冮張顒佹鏉烆剨绱氶妴?- 鐏忎浇顥婇崘鍛摍鐎电钖勯敍鍫㈠墾閻?娑撴繂宓?閺傚洦婀伴敍澶屾畱閸ф劖鐖ｉ弰?*閻╃顕亸浣筋棅閸樼喓鍋?*閻ㄥ嫸绱遍弶璺ㄩ獓 `gr_*`閵嗕梗segment`閵嗕梗via`閵嗕梗zone` 閻ㄥ嫬娼楅弽鍥ㄦЦ**閺夎法绮风€电懓娼楅弽?*閵嗗倷绶烽幑顕嗙窗`F6P6:382`閿涘牏鍓ㄩ惄?`(at 0 0)`閿涘矁鈧苯鐨濈憗鍛躬 `(at 156.141895 87.9266)`閿涘鈧?
### 2.3 閸忚泛鐣犻弫鏉库偓鐓庣摟濞?
- 缁惧灝顔?`(width 0.25)`閵嗕梗(stroke (width 0.05) (type solid))`閿涙m 濞搭喚鍋ｉ敍鍧凢6P6:5736`閵嗕梗F6P6:5069`閿涘鈧?- `(size 0.93 0.98)`閿涘牏鍓ㄩ惄?X/Y 鐏忓搫顕敍澶堚偓涔?drill 0.4064)`閵嗕梗(roundrect_rratio 0.25)`閿涘牊妫ら柌蹇曠堪濮ｆ柧绶ラ敍?~1閿涘鈧?- 閺佸瓨鏆熺拠顓濈疅鐎涙顔岄敍姘湴閸欐灚鈧梗(priority 1)`閵嗕梗(island_removal_mode 0)`閵嗕梗(hatch_orientation 0)`閵?
---

## 3. `layers` 濞?
### 3.1 鐎圭偤妾弶锛勬窗閺嶇厧绱?
```
(key "閸氬秶袨" signal | user ["閻劍鍩涢崚顐㈡倳"])
```
- 缁?1 娑?token 閺?*鐏炲倸褰块敍鍫熸殻閺佸府绱?*閿涙稓顑?2 娑擃亝妲?*鐟欏嫯瀵栭崥宥忕礄韫囧懘銆忛崝鐘茬穿閸欏嚖绱?*閿涙稓顑?3 娑擃亝妲哥猾璇茬€烽敍娑氼儑 4 娑擃亝妲搁崣顖炩偓澶屾畱**閻劍鍩涢崚顐㈡倳閿涘牆濮炲鏇炲娇閿?*閵?- 缁鐎烽崣鏍р偓纭风窗`signal` / `power` / `mixed` / `jumper` / `user`閿涘潐ev-docs閿涙哎鈧畱an be defined as `jumper`, `mixed`, `power`, `signal`, or `user`閵嗗稄绱?https://dev-docs.kicad.org/en/file-formats/sexpr-pcb/>閿涘鈧倹鐗遍張顑胯厬闁炬粌鐪版稉鈧?`signal`閿涘矂娼柧婊冪湴娑撯偓瀵?`user`閵?- 閺冪姴鍩嗛崥宥嗘**閻胶鏆愮粭?4 娑?token**閿涘牅绗夐弰顖溾敄娑撹绱氶敍姝?25 "Edge.Cuts" user)`閿涘潉F6P6:25`閿涘鈧?
### 3.2 F6P6 鐎瑰本鏆?24 妞ょ櫢绱欓崢鐔告瀮閻撗勫Ρ閿涘畭F6P6:10-35`閿?
```
	(layers
		(0 "F.Cu" signal "Top Layer")
		(2 "B.Cu" signal "Bottom Layer")
		(9 "F.Adhes" user "F.Adhesive")
		(11 "B.Adhes" user "B.Adhesive")
		(13 "F.Paste" user "Top Paste")
		(15 "B.Paste" user "Bottom Paste")
		(5 "F.SilkS" user "Top Overlay")
		(7 "B.SilkS" user "Bottom Overlay")
		(1 "F.Mask" user "Top Solder")
		(3 "B.Mask" user "Bottom Solder")
		(17 "Dwgs.User" user "User.Drawings")
		(19 "Cmts.User" user "User.Comments")
		(21 "Eco1.User" user "User.Eco1")
		(23 "Eco2.User" user "User.Eco2")
		(25 "Edge.Cuts" user)
		(27 "Margin" user)
		(31 "F.CrtYd" user "F.Courtyard")
		(29 "B.CrtYd" user "B.Courtyard")
		(35 "F.Fab" user)
		(33 "B.Fab" user)
		(39 "User.1" user "Mechanical 1")
		(41 "User.2" user)
		(43 "User.3" user)
		(45 "User.4" user)
	)
```

**閺?24 妞ょ櫢绱濇稉宥嗘Ц 32 妞?*閿涘牅鎹㈤崝鈩冨伎鏉╀即鍣烽惃?32 閹稿洨娈戦弰顖樷偓灞炬付婢?32 娑擃亪鎽愮仦鍌樷偓宥忕幢dev-docs閵嗗瓔apacity閵嗗秷濡敍?0 total layers / 32 copper layers / 8 paired technical / 4 user predefined / 1 outline / 1 margin / 9 optional user閿涘鈧倸鐪伴弫鎵暠閺夊灝鐡?*鐎圭偤妾崥顖滄暏**閻ㄥ嫬鐪伴崘鍐茬暰閿涙8T6-R1 婢舵矮绔寸悰?`(63 "User.13" user "Mechanical13")`閿涘苯鍙?25 妞ょ櫢绱檂C8T6-R1:11-35`閿涘鈧?
濞夈劍鍓伴敍?*閺夛紕娲版い鍝勭碍娑撳秵妲搁幐澶婄湴閸欏嘲宕屾惔?*閿涘矁鈧本妲?KiCad 閻ㄥ嫬娴愮€规碍鐏囨稉楣冦€庢惔蹇ョ礄闁炬粌鐪伴幐澶婂綌鐏炲倿銆庢惔蹇撴躬閸撳稄绱濋崗璺烘倵閹垛偓閺堫垰鐪伴幐?Adhes閳墾aste閳壌ilkS閳墷ask閳墬wgs閳墫mts閳墮co1閳墮co2閳墮dge.Cuts閳墷argin閳墫rtYd閳墯ab閳壏ser.*閿涘鈧倷绗佹禒鐣屽缁斿鐗遍張顒婄礄`F6P6`閵嗕梗C8T6-R1`閵嗕梗tinytapeout:19-51`閿涘銆庢惔蹇撶暚閸忋劋绔撮懛娣偓?
### 3.3 鐏炲倸褰块崣鏍р偓鑹邦潐閸掓瑱绱?*娴犺濮熼柌灞烩偓瀛杗1.Cu 閻?2閵嗗秵妲搁柨娆戞畱**閿?
鐏炲倸褰?= KiCad 閸愬懘鍎撮弸姘閸婄》绱濈憴鍕伐閿?
- **閸嬭埖鏆?= 闁炬粌鐪?*閿涙瓪F.Cu = 0`閿涘畭B.Cu = 2`閿?*閹帒鐣?*閿涘奔绗岄柧婊冪湴閺佷即鍣洪弮鐘插彠閿涘绱濋崘鍛湴 `In1.Cu = 4`閿涘畭In2.Cu = 6`閿涘畭In3.Cu = 8` 閳?`In30.Cu = 62`閵?- **婵傚洦鏆?= 閹垛偓閺堫垰鐪?*閿涙瓪F.Mask 1`閵嗕梗B.Mask 3`閵嗕梗F.SilkS 5`閵嗕梗B.SilkS 7`閵嗕梗F.Adhes 9`閵嗕梗B.Adhes 11`閵嗕梗F.Paste 13`閵嗕梗B.Paste 15`閵嗕梗Dwgs.User 17`閵嗕梗Cmts.User 19`閵嗕梗Eco1.User 21`閵嗕梗Eco2.User 23`閵嗕梗Edge.Cuts 25`閵嗕梗Margin 27`閵嗕梗B.CrtYd 29`閵嗕梗F.CrtYd 31`閵嗕梗B.Fab 33`閵嗕梗F.Fab 35`閵嗕梗User.N = 37 + 2N`閿涘潉User.1 39` 閳?`User.9 55`閵嗕梗User.13 63`閿涘鈧?
鐠囦焦宓侀敍?
- 4 鐏炲倹婢橀敍鍫㈡埂鐎?KiCad 閺傚洣娆㈤敍濉inytapeout:19-23`閿?  ```
  		(0 "F.Cu" signal)
  		(4 "In1.Cu" signal)
  		(6 "In2.Cu" signal)
  		(2 "B.Cu" signal)
  ```
  閸氬本鐗辩憴?`kit-dev-coldfire-xilinx_5213.kicad_pcb:15-19`閵?- 12 鐏炲倹婢?`vme-wren:10-22`閿涙瓪0 F.Cu`閵嗕梗4 In1`閵嗕梗6 In2` 閳?`22 In10`閵嗕胶鍔ч崥?`2 B.Cu`閵嗗倸褰茬憴?`B.Cu` 濮樻瓕绻欓弰?2閿涘苯鍞寸仦鍌欑矤 4 闁帒顤冮妴?- `User.9 = 55`閿涙瓪tinytapeout:50`閿涙矖User.13 = 63`閿涙瓪C8T6-R1:35`閵?
**閻㈢喐鍨?4 鐏炲倹婢橀惃鍕劀绾喖鍟撳▔?*閿涘牆婀?`F.Cu` 娑斿鎮楅妴涔.Cu` 娑斿澧犻幓鎺戝弳閿涘矂鎽愮仦鍌涘瘻閸欑姴鐪版い鍝勭碍閹烘帒鍨敍澶涚窗

```
		(0 "F.Cu" signal "Top Layer")
		(4 "In1.Cu" signal "GND")     ; 閸愬懎鐪?		(6 "In2.Cu" signal "PWR")     ; 閸愬懎鐪?		(2 "B.Cu" signal "Bottom Layer")
		(9 "F.Adhes" user "F.Adhesive")
		閳ワ讣绱欓崗鏈电稇閹垛偓閺堫垰鐪版稉宥呭綁閿?```
閸掝偄鎮曢崣顖滄阜閻ｃ儻绱檂(0 "F.Cu" signal)` 閸?demo 娑擃厼姘ㄩ弰顖涙￥閸掝偄鎮曢崘娆愮《閿涘鈧?
### 3.4 娑撳秷顩﹀蹇斿竴閻ㄥ嫬鐪?
閼汇儱鐨濈憗?鐠ф壆鍤庨悽銊ュ煂閺屾劕鐪伴懓?`layers` 濞堢敻鍣峰▽鈩冩箒鐠囥儱鐪伴敍灞炬瀮娴犳湹绗夐崥鍫熺《閵嗗倹娓剁亸蹇涙肠閸氬牆缂撶拋顕嗙窗`F.Cu`閵嗕梗B.Cu`閵嗕梗F.Mask`閵嗕梗B.Mask`閵嗕梗F.SilkS`閵嗕梗B.SilkS`閵嗕梗F.Paste`閵嗕梗B.Paste`閵嗕梗Edge.Cuts`閵嗕梗F.CrtYd`閵嗕梗F.Fab`閿涘牐鍒涢悧鍥ㄦ緲鐢摜鏁ら敍澶堚偓鍌氱湴娑撳秴鍟撻崗銊︽ KiCad 娴犲秷鍏橀幍鎾崇磻閿涘牆鐤勫ù瀣剁窗缁?10 閼哄倻娈戦張鈧亸蹇旀瀮娴犺泛褰ф竟鐗堟 6 鐏炲偊绱滵RC 闁俺绻冮敍澶涚礉娴?`*.Cu` 娑斿琚柅姘跺帳缁楋缚绱扮仦鏇炵磻閹存劑鈧苯鍑℃竟鐗堟閻ㄥ嫰鎽愮仦鍌樷偓宥冣偓?
---

## 4. `net` 濞?閳ユ柡鈧?**KiCad 10 瀹告彃褰囧☉鍫㈢秹缂佹粌褰跨悰?*

### 4.1 鐎圭偞绁撮敍姝?0 閺嶉攱婀伴柌灞剧梾閺堝銆婄仦?`(net 閳?` 濞?
鐎?16 娑?CH32 閺嶉攱婀伴柅鎰缂佺喕顓搁敍?
| 缂佺喕顓告い?| 缂佹挻鐏?|
|---|---|
| 妞よ泛鐪?`^\t\(net ` 閸戣櫣骞囧▎鈩冩殶 | **16 娑擃亝鏋冩禒璺哄弿闁劋璐?0** |
| `(net 閺佹澘鐡 瑜般垹绱￠崙铏瑰箛濞嗏剝鏆?| **閸忋劑鍎存稉?0** |
| `(net "閸氬秶袨")` 瑜般垹绱￠崙铏瑰箛濞嗏剝鏆?| 濮ｅ繑鏋冩禒?744 ~ 3210 濞?|

娓氬绱癭F6P6:5738` `(net "NetP1_2")`閵嗕梗F6P6:386` `(net "VCC")`閵嗕梗F6P6:507` `(net "GND")`閵?缂冩垹绮堕崥宥呮躬閺傚洣娆㈡稉顓犳畱娴ｈ法鏁よぐ銏犵础缂佺喕顓搁敍鍦?08C閿涘绱癭(net "GND")` 1069 濞喡扳偓涔?net "PA14")` 109閵嗕梗(net "VDD")` 82閵嗕梗(net "+5V")` 79 閳ワ讣绱欓崥?`+`閵嗕梗/` 缁涘鐡х粭锔肩礉鐟?`F8U6:4662` `(net "PA13/PA12")`閿涘鈧?
**缂佹捁顔?*閿涙iCad 10 閻?`.kicad_pcb` 娑擃叏绱濈純鎴犵捕閻?*閸氬秴鐡х€涙顑佹稉?*閺嶅洩鐦戦敍灞剧梾閺堝缍夌紒婊冨娇閿涘奔绡冨▽鈩冩箒缂冩垹绮剁悰銊︻唽閵嗗倻鍓ㄩ惄?鐠ф壆鍤?鏉╁洤鐡?zone 閸忋劑鍎撮崘?`(net "閸氬秶袨")`閵嗕敬ND **濞屸剝婀佹禒璁崇秿閻楄鐣╅幀?*閿涘苯褰ч弰顖涙珮闁艾鎮曠€涙绱辩粚铏圭秹缂佹粌鍟撴担?`(net "")`閿涘牊婀崷銊︾壉閺堫兛鑵戠憴鍌氱檪閸掑府绱濈仦鐐村腹濞村鍟撳▔?閳?閵嗗本婀涵顔款吇閵嗗稄绱氶妴?
### 4.2 KiCad 閳? 閻ㄥ嫭妫崘娆愮《閿涘牏鏁撻幋鎰珤閼汇儵娓堕崗鐓庮啇閺冄呭閿?
```
118: 	(net 0 "")
119: 	(net 1 "/NET1")
120: 	(net 2 "/NET2")
```
娓氭繃宓侀敍姝歵est_pads_inside_pads.kicad_pcb:118-120`閿涘湠iCad 9 鏉堟挸鍤敍澶堚偓鍌涱劃閺冭泛绱╅悽銊︽Ц `(net 2 "/NET2")`閿涘潉閸氬奔绗?225`閿涘鈧浇铔嬬痪?`(net 1)`閿涘潉StickHub:33934`閿涘鈧簝one `(net 1)` + `(net_name "GND")`閿涘潉StickHub:44062-44063`閿涘鈧?*缂冩垹绮堕崣铚傜矤 0 瀵偓婵绱? 閸欓攱妲哥粚铏圭秹缂?`""`閵?*

dev-docs 娴犲秶鍔ч崣顏呭伎鏉╃増妫崘娆愮《閿涘苯鑻熺粔?nets 濞堢偣鈧equired閵嗗稄绱?https://dev-docs.kicad.org/en/file-formats/sexpr-pcb/>閵嗗ets Section閵嗗稄绱氶垾鏂衡偓鏃囩箹娑?v10 閺嶉攱婀伴惌娑氭禈閿?*娴犮儲鐗遍張顑胯礋閸?*閵?
---

## 5. `footprint` 濞?
### 5.1 鐎瑰本鏆ｉ惇鐔风杽閺嶈渹绶?1閿? 閻掑﹦娲忕拹瀵稿閻㈢敻妯嗛敍鍧凜HXXX:0603`閿涘畭F6P6:267-397`閿涘奔绔寸€涙婀弨鐧哥礆

```
	(footprint "CHXXX:0603"
		(layer "F.Cu")
		(uuid "1c095068-9cc2-4708-8299-e9b52ca8b610")
		(at 156.141895 87.9266)
		(property "Reference" "R2"
			(at -2.079257 -0.01939 0)
			(unlocked yes)
			(layer "F.SilkS")
			(uuid "6cb52f2a-3c3d-4003-9a05-ee4124f946bf")
			(effects
				(font
					(size 0.889 0.889)
					(thickness 0.1778)
				)
			)
		)
		(property "Value" "1K"
			(at 0.080433 2.06356 0)
			(unlocked yes)
			(layer "F.SilkS")
			(hide yes)
			(uuid "ebde0cf5-dba8-4b2c-aabd-82cc0ac10f4d")
			(effects
				(font
					(size 0.889 0.889)
					(thickness 0.1778)
				)
			)
		)
		(property "Datasheet" ""
			(at 0 0 0)
			(layer "F.Fab")
			(hide yes)
			(uuid "b6ec0102-2888-4af5-9686-d2421c1b29d3")
			(effects
				(font
					(size 1.27 1.27)
				)
			)
		)
		(property "Description" ""
			(at 0 0 0)
			(layer "F.Fab")
			(hide yes)
			(uuid "7bd8b2e7-cfdd-4c9b-a850-776dfb4f4289")
			(effects
				(font
					(size 1.27 1.27)
				)
			)
		)
		(path "/0fa30655-a917-43b1-bebc-2b702a637c8e/f9ec6382-931d-5b42-bdfd-c86756547c1f")
		(sheetname "CH32V203F-R0-1v0")
		(sheetfile "CH32V203F-R0-1v0.kicad_sch")
		(duplicate_pad_numbers_are_jumpers no)
		(fp_line
			(start -0.765 -0.79)
			(end 0.37 -0.79)
			(stroke
				(width 0.2)
				(type solid)
			)
			(layer "F.SilkS")
			(uuid "1502b987-4d08-456d-8725-f52d876a960c")
		)
		閳ワ讣绱欓崗?6 閺?fp_line閿涘苯娼庢稉?F.SilkS閿?		(pad "1" smd rect
			(at 0 0)
			(size 0.93 0.98)
			(layers "F.Cu" "F.Mask" "F.Paste")
			(net "VCC")
			(uuid "59f7fe97-b4cb-41a3-866d-49c6d4180ff8")
		)
		(pad "2" smd rect
			(at 1.54 0)
			(size 0.93 0.98)
			(layers "F.Cu" "F.Mask" "F.Paste")
			(net "NetLED1_1")
			(uuid "dd0ddabb-3528-45c1-a743-754e2eb21f36")
		)
		(embedded_fonts no)
	)
```

鐎涙顔岄柅鎰蒋鐟欙綁鍣撮敍?
| 鐎涙顔?| 閸氼偂绠?| 娓氭繃宓?|
|---|---|---|
| `"CHXXX:0603"` | 鎼存捇鎽奸幒?`鎼存挻妯€缁?鐏忎浇顥婇崥宄橀敍娑楃瘍閸欘垰褰ч崘娆忕殱鐟佸懎鎮曢幋?`""`閵嗗倻顑囨稉澶嬵唽 token 閻ㄥ嫬鐡х粭锔胯閵?| dev-docs sexpr-intro閵嗗ibrary Identifier閵?|
| `(layer "F.Cu")` | 鐏忎浇顥婇幍鈧崷銊╂桨閿涙矖F.Cu` = 濮濓綁娼伴敍瀹岯.Cu` = 閼冲矂娼伴敍鍫ｅ剹闂堛垹鐨濈憗鍛敶閸ф劖鐖?X 閸欐牕寮介敍澶堚偓?| `F6P6:268` |
| `(uuid "...")` | 閺夊灝鍞撮崬顖欑 v4 UUID閵?| `F6P6:269` |
| `(at X Y [ROT])` | 鐏忎浇顥婇崢鐔哄仯缂佹繂顕崸鎰垼 + 闁棙妞傞柦鍫熸鏉烆剝顫楅敍鍫濆閿涘鈧?| `F6P6:270`閿涘畭F6P6:4417` `(at 151.425935 102.7012 180)` |
| `(property "Reference" "R2" 閳?` | v10 閻?`property` 閹佃儻娴囬崣鍌濃偓鍐ㄥ娇/閸?閺佺増宓侀幍瀣斀/閹诲繗鍫敍?*娑撳秴鍟€閻?`fp_text reference/value`**閿?6 娑擃亝鐗遍張顒傜埠鐠佲槄绱癭fp_text reference` 閸戣櫣骞?**0** 濞嗏槄绱漙fp_text user` 閸戣櫣骞?130 濞嗏槄绱氶妴鍌氱摍妞ょ櫢绱癭(at)` 閻╃顕崸鎰垼+鐟欐帒瀹抽妴涔?unlocked yes)`閿涘牊鏋冮張顒€褰查懛顏嗘暠閺冨娴嗛敍澶堚偓涔?layer)`閵嗕梗(hide yes)`閵嗕梗(uuid)`閵嗕梗(effects (font (size h w) (thickness t)))`閵?| `F6P6:271-317`閿涙稓绮虹拋鈥冲經瀵板嫸绱伴崗銊╁劥 16 娑?CH32 閺嶉攱婀?|
| 妞ゅ搫绨?| Reference 閳?Value 閳?Datasheet 閳?Description 閳?`(path)` 閳?`(sheetname)` 閳?`(sheetfile)` 閳?`(duplicate_pad_numbers_are_jumpers no)` 閳?閸ユ儳鑸?閳?閻掑﹦娲?閳?`(embedded_fonts no)`閵?| `F6P6:271-396` |
| `(path "/閳?閳?)` | 鐎电懓绨查崢鐔烘倞閸ュ墽顑侀崣椋庢畱鐏炲倻楠囩捄顖氱窞閿涘湶UID 娑撹绱氶敍宀€鍑介弶鎸庢瀮娴犺泛褰查惇浣烘殣閵?| `F6P6:318` |
| `(sheetname)` / `(sheetfile)` | 閺夈儲绨崶鍓х剨閸?閺傚洣娆㈤崥宥忕礉缁绢垱婢橀弬鍥︽閸欘垳娓烽悾銉ｂ偓?| `F6P6:319-320` |
| `(duplicate_pad_numbers_are_jumpers no)` | v10 閺傛澘顤冨鈧崗绛圭幢`yes` 閺冭泛鎮撻崣椋庡墾閻╂顫嬫稉楦跨儲缁惧尅绱欓崗浣筋啅閻厽甯撮敍澶堚偓?| `F6P6:321` |
| `(fp_line 閳?` | 鐏忎浇顥婇崘鍛禈瑜邦潿鈧繖(start)/(end)` 閻╃顕崸鎰垼閿涘畭(stroke (width) (type))`閿涘畭(layer "F.SilkS")`閿涘畭(uuid)`閵?| `F6P6:322-331` |
| `(pad 閳?` | 鐟?5.3閵?| `F6P6:382-395` |
| `(embedded_fonts no)` | 鐏忎浇顥婇張顐㈢啲閸戣櫣骞囬敍瀵?0 閻楄婀侀妴?| `F6P6:396` |

**`(attr smd)` 閸?16 娑?v10 閺嶉攱婀版稉顓濈濞嗭繝鍏樺▽鈥冲毉閻?*閿涘牓鈧劖鏋冩禒鍓佺埠鐠佲€冲弿娑?0閿涘绱濋懓?KiCad 9 閸樼喓鏁撶亸浣筋棅闁插本婀侀敍鍧凟uroCard:178` `(attr exclude_from_pos_files exclude_from_bom)`閵嗕梗test_pads:178` `(attr through_hole)`閿涘鈧倹鏋冨锝呯暰娑斿娈戠拠顓熺《閺勵垽绱?```
(attr TYPE [board_only] [exclude_from_pos_files] [exclude_from_bom])
```
TYPE 閳?`smd` | `through_hole`閿涘潐ev-docs sexpr-intro閵嗗瓗ootprint Attributes閵嗗稄绱氶妴?*缂佹捁顔?*閿涙瓪attr` 閺勵垰褰查柅澶婄摟濞堢绱檝10 閺嶉攱婀扮紓铏规阜閸楀啿褰茬悮?KiCad 10 閸愭瑥鍤?鐠囪褰囬敍澶涚幢閻㈢喐鍨氶崳銊ョ紦鐠侇喖鍟撴稉?`(attr smd)` 閹存牜鏁?`(attr through_hole)`閿涘奔浜掓笟?DRC/鐟佸懘鍘ゆ潏鎾冲毉鐞涘奔璐熷锝団€橀妴?
### 5.2 鐎瑰本鏆ｉ惇鐔风杽閺嶈渹绶?2閿涙艾顦块懘?IC閿涘潉CHXXX:TSSOP20`閿涘畭F6P6:4414-4671`閿涘矁濡柅澶涚礆

婢舵挳鍎撮敍鍧凢6P6:4414-4468`閿涘绱?
```
	(footprint "CHXXX:TSSOP20"
		(layer "F.Cu")
		(uuid "ed769ec4-9c1f-4210-9920-1a147794772e")
		(at 151.425935 102.7012 180)
		(property "Reference" "U2" 閳?)
		(property "Value" "CH32V203F6" 閳?(hide yes) 閳?
		(property "Datasheet" "" 閳?
		(property "Description" "" 閳?
		(path "/78d10255-6c80-4343-88a5-f96e711650dc/6fe70268-fc4c-5543-987e-d0916967ef9e")
		(sheetname "CH32V203F-R0-1v0")
		(sheetfile "CH32V203F-R0-1v0.kicad_sch")
		(duplicate_pad_numbers_are_jumpers no)
		(fp_line 閳?)   ; 娑撴繂宓冩径鏍ц埌閿涘苯顦块弶?```

閻掑﹦娲忛敍鍧凢6P6:4530-4563`閿?0 閼存熬绱? 閼?rect閵嗕礁鍙炬担?oval閿涘苯鍙忛柈銊╂鐏忎浇顥婇弮瀣祮 270鎺抽敍澶涚窗

```
		(pad "1" smd rect
			(at 0 0 270)
			(size 1.016 0.3048)
			(layers "F.Cu" "F.Mask" "F.Paste")
			(net "BOOT0")
			(uuid "b0b2e12d-88d3-4588-87ba-28aa53a3e00c")
		)
		(pad "2" smd oval
			(at 0.65024 0 270)
			(size 1.016 0.3048)
			(layers "F.Cu" "F.Mask" "F.Paste")
			(net "PD0")
			(uuid "f3db9981-bbd5-449f-826e-23fd636d0c73")
		)
		閳?```

閸忚泛鐣犻惇鐔风杽鐏忎浇顥婇敍? 閼?SOT-23閿涘潉F6P6:398-525`閿涘鈧讣IP2 閻╁瓨褰冮敍鍧凢6P6:2879-2994`閿涘鈧浮DC12閿涘潉F6P6:2643-2878`閿涘鈧箑YPE-C閿涘潉F6P6:975-1301`閿涘鈧倸甯悽?KiCad 鐏忎浇顥婇崣顖氬棘閼?`EuroCard:121-226`閿涘牆鎯?`(locked yes)`閵嗕梗(descr 閳?`閵嗕梗(tags 閳?`閿涘鈧?
### 5.3 `pad` 閻ㄥ嫬鐣弫纾嬵嚔濞夋洑绗岄崶娑氼潚閻喎鐤?shape

閺傚洦銆傜紒娆忓毉閻ㄥ嫰銆庢惔蹇ョ礄dev-docs sexpr-intro閵嗗瓗ootprint Pad閵嗗稄绱氶敍?
```
(pad "NUMBER" TYPE SHAPE
  POSITION_IDENTIFIER
  [(locked)]
  (size X Y)
  [(drill DRILL_DEFINITION)]
  (layers "鐏?" "鐏?" 閳?
  [(property PROPERTY)] [(remove_unused_layer)] [(keep_end_layers)]
  [(roundrect_rratio RATIO)] [(chamfer_ratio RATIO)] [(chamfer 鐟欐帒鍨悰?]
  (net 閳?
  (uuid UUID)
  [(pinfunction "閳?)] [(pintype "閳?)] [(die_length 閳?]
  [(solder_mask_margin 閳?] [(solder_paste_margin 閳?] [(solder_paste_margin_ratio 閳?]
  [(clearance 閳?] [(zone_connect 閳?] [(thermal_width 閳?] [(thermal_gap 閳?]
  [CUSTOM_PAD_OPTIONS] [CUSTOM_PAD_PRIMITIVES]
)
```
- TYPE閿涙瓪thru_hole` | `smd` | `connect` | `np_thru_hole`
- SHAPE閿涙瓪circle` | `rect` | `oval` | `trapezoid` | `roundrect` | `custom`
- `roundrect_rratio`閿涙艾娓剧憴鎺戝磹瀵?= 鐠囥儲鐦笟?鑴?min(size)閿?~1
- drill閿涙瓪(drill 0.6)`閿涘牆娓剧€涙棑绱氶幋?`(drill oval 0.6 1.2)`閿涘牊蝎鐎涙棑绱癭(drill oval 濡茶棄顔?X 濡蹭粙鏆?`閿涘绱濋崣顖氬 `(offset X Y)`
- `layers`閿涙瓪"F.Cu"`/`"B.Cu"`/闁岸鍘?`"*.Cu"`閵嗕梗"*.Mask"`閵嗕梗"*.Paste"`閵嗕梗"*.SilkS"`

**閿涘潊閿涘ˇsmd roundrect`**閿涘潉C8T6-R1:876-885`閿涘苯鎯堥崐鎺曨潡閿涘绱?
```
		(pad "1" smd roundrect
			(at 0 0 180)
			(size 1.27 1.778)
			(layers "F.Cu" "F.Mask" "F.Paste")
			(roundrect_rratio 0.25)
			(chamfer_ratio 0.25)
			(chamfer top_left top_right bottom_left bottom_right)
			(net "PC14")
			(uuid "c2060aeb-3c10-4587-85b1-2db2b458a532")
		)
```
閿涘潉chamfer*` 娑撳銆嶉弰顖氬讲闁娈戦敍娑楃瑝缂佹瑥鍨痪顖氭妇鐟欐帇鈧繖layers` 閻ㄥ嫪鍔熼崘娆撱€庢惔?KiCad 閸ュ搫鐣炬稉?`"F.Cu" "F.Mask" "F.Paste"`閿涘澊10 閺嶉攱婀?`F6P6:385` 娑?v9 閸樼喓鏁?`tinytapeout:834` 娑撯偓閼疯揪绱氶敍娑溞掗弸鎰珤娑撳秳绶风挧鏍€庢惔蹇娾偓鏂衡偓鏃€鍨滈崷銊︽付鐏忓繑鏋冩禒鍫曞櫡閸愭瑦鍨?`"F.Cu" "F.Paste" "F.Mask"` 閺?DRC 閸氬本鐗遍柅姘崇箖閿涘奔绲惧楦款唴閻撗勫Ρ KiCad 閻ㄥ嫰銆庢惔蹇嬧偓鍌︾礆

**閿涘潌閿涘ˇthru_hole circle`**閿涘潉F6P6:2273-2282`閿涘苯鐢悜顓犲墾閻╂顫楁惔锔肩礆閿?
```
		(pad "0" thru_hole circle
			(at -2.99999 2.69999)
			(size 2.6 2.6)
			(drill 2.2)
			(layers "*.Cu" "*.Mask")
			(remove_unused_layers no)
			(net "GND")
			(thermal_bridge_angle 90)
			(uuid "81547f18-3a97-4209-99a0-0585435b0acf")
		)
```

**閿涘潏閿涘ˇthru_hole oval`**閿涘潉F6P6:1102-1110`閿涘本蝎鐎涙棑绱氶敍?
```
		(pad "0" thru_hole oval
			(at -4.32 0.97)
			(size 1 2.1)
			(drill oval 0.6 1.7)
			(layers "*.Cu" "*.Mask")
			(remove_unused_layers no)
			(net "GND")
			(uuid "d1ba46dd-38cb-4415-8f01-03ff40bf1869")
		)
```

**閿涘潐閿涘ˇthru_hole roundrect`**閿涘潉F6P6:2293-2304`閿? 閼存碍鏌熻ぐ銏㈠墾閻╂ê鐖堕悽顭掔礆閿?
```
		(pad "1" thru_hole roundrect
			(at 0 0)
			(size 1.4732 1.4732)
			(drill 0.9652)
			(layers "*.Cu" "*.Mask")
			(remove_unused_layers no)
			(roundrect_rratio 0.25)
			(chamfer_ratio 0.25)
			(chamfer top_left top_right bottom_left bottom_right)
			(net "+5V")
			(uuid "463d6714-ecdc-42af-a81e-bc203f360813")
		)
```

**閿涘潒閿涘ˇsmd circle`** 閳?16 娑?v10 閺嶉攱婀版稉?*濞屸剝婀?*閿涘湗6P6 閸楁洑閲滈弬鍥︽閸?pad shape 缂佺喕顓告稉鐚寸窗`smd rect` 57閵嗕梗thru_hole circle` 30閵嗕梗smd oval` 19閵嗕梗thru_hole oval` 7閵嗕梗thru_hole rect` 5閵嗕梗thru_hole roundrect` 1閿涘本妫?`smd circle`閿涙矖smd roundrect` 閸?C8T6-R1 缁涘鍙剧€瑰啯鐗遍張顒勫櫡閺堝绱氶妴鍌滄埂鐎?`smd circle` 閸愭瑦纭堕崣?KiCad 9 鐎规ɑ鏌?demo閿涘潉custom_pads_test:259-264`閿涘本鏁為幇蹇旀Ц v9 閺佹澘鐡х純鎴犵捕閸愭瑦纭堕敍澶涚窗

```
		(pad "2" smd circle
			(at 3.048 -1.524)
			(size 2.6 2.6)
			(layers "F.Cu" "F.Mask" "F.Paste")
			(net 1 "/PAD2")
			(pintype "passive")
			(uuid "fe3cd681-ffb7-42aa-801e-149ba3d2cb73")
		)
```
閹广垺鍨?v10 閸欘亪娓堕幎?`(net 1 "/PAD2")` 閸愭瑦鍨?`(net "/PAD2")`閵?
**閿涘潚閿涘ˇsmd rect` / `smd oval`**閿涙俺顫?5.1 娑?`F6P6:4537-4543`閵?
### 5.4 鐏忎浇顥婇崘鍛従鐎瑰啫娴樿ぐ顫礄閸欘垶鈧绱?
- `fp_line`閿涙瓪F6P6:322-331`
- `fp_rect`閿涙瓪(start)(end)(stroke (width)(type))(fill yes|no)(layer)(uuid)` 閳?閻喎鐤勬笟?`V208C:443-453`閿?  ```
  		(fp_rect
  			(start -9.86001 -4.97621)
  			(end -10.36 -0.85621)
  			(stroke
  				(width 0)
  				(type default)
  			)
  			(fill yes)
  			(layer "F.Mask")
  			(uuid "abd1e6f3-a53b-4756-b2f9-1d0761b684ed")
  		)
  ```
- `fp_circle`閿涙瓪F6P6:1092-1101`閿涘潉(center)(end)(stroke)(fill no)(layer)(uuid)`閿?- `fp_text user`閿涙瓪F6P6:946-958` 閳ユ柡鈧?`(fp_text user "+" (at 閳? (unlocked yes) (layer "F.SilkS") (uuid 閳? (effects 閳?)`
- `fp_text_box` / `fp_poly` / `fp_arc` / `(model 閳?`閿涙10 閺嶉攱婀伴柌?`fp_arc` 閺堝绱檂F6P6:207` 闂勫嫯绻庨敍澶涚礉`fp_poly`閵嗕梗fp_text_box`閵嗕梗model` 閸?F6P6 娑擃厺璐?0閿涙稖顕㈠▔鏇☆潌 dev-docs sexpr-intro閵嗗瓗ootprint Graphics Items閵嗗秲鈧?
---

## 6. `segment` / `via` / `arc`閿涘牐铔嬬痪璺ㄨ閿?
### 6.1 `segment`閿涘湠iCad 10 閸樼喐鐗遍敍瀹岶6P6:5733-5740`閿?
```
	(segment
		(start 138.650195 95.8006)
		(end 138.682695 95.8006)
		(width 0.508)
		(layer "F.Cu")
		(net "NetP1_2")
		(uuid "0334acbf-b0a3-4bfc-af80-667dbc782691")
	)
```
妞ゅ搫绨崶鍝勭暰閿涙瓪start` 閳?`end` 閳?`width` 閳?`layer` 閳?`net` 閳?`uuid`閵嗗倸鍙忛柈銊︾壉閺堫兛绔撮懛杈剧礄460 閺壜よ泲缁惧尅绱漙F6P6`閿涘鈧?
### 6.2 `via`閿涘湠iCad 10 閸樼喐鐗遍敍瀹岶6P6:5781-5792`閿?
```
	(via
		(at 138.682695 95.8006)
		(size 0.7112)
		(drill 0.4064)
		(layers "F.Cu" "B.Cu")
		(tenting
			(front yes)
			(back yes)
		)
		(net "NetP1_2")
		(uuid "b5c94a30-70e5-418e-a5c5-ec1deb0412c7")
	)
```
- `(tenting (front yes) (back yes))` 閺?**v10 閺傛澘顤?*閿涙9 閻?via 濞屸剝婀佹潻娆庣濞堢绱檂StickHub:33929-33936` 閸欘亝婀?at/size/drill/layers/net/uuid閿涘鈧?- 闁艾鐡熼惇浣烘殣 via 缁鐎?token閿涙稓娲哥€?瀵邦喖鐡熼崷?`via` 閸氬骸濮?`blind` / `micro`閿涘潐ev-docs sexpr-pcb閵嗗rack Via閵嗗稄绱濋張顒€婀撮弽閿嬫拱閺冪姵顒濇笟?閳?閸愭瑦纭堕張顏勭杽濞村绱氶妴?- 閸愬懎鐪版潻鐐村复閻?`(layers "F.Cu" "In1.Cu")`閵?
### 6.3 `arc`閿涘牐铔嬬痪鍨妇瀵嶇礉`F8U6:4656-4664`閿?
```
	(arc
		(start 157.73673 94.538505)
		(mid 157.803685 94.37686)
		(end 157.96533 94.309905)
		(width 0.2032)
		(layer "B.Cu")
		(net "PA13/PA12")
		(uuid "4592ec37-c957-4d42-9adc-ec1de64481bb")
	)
```

### 6.4 閹烘帒绔?
`segment`/`via`/`arc` 閸︺劍鏋冩禒鍫曞櫡**閹稿顕挒鈥冲敶闁劌鍨庣紒鍕唉閺囧灝鍤悳?*閿涘奔绗夐弰顖氬帥閸忋劑鍎?segment 閸愬秴鍙忛柈?via閿涘潉F6P6:5733-5804`閿? 閺?segment 閳?2 娑?via 閳?缂佈呯敾 segment閿涘鈧倻鏁撻幋鎰珤閸欘垯浜掗妴灞藉帥閹碘偓閺?segment閵嗕礁鍟€閹碘偓閺?via閵嗕礁鍟€閹碘偓閺?arc閵嗗稄绱濋崶鐘辫礋閺傚洦銆傞弰搴ｂ€樻い鍝勭碍娑撳秵鏅遍幇鐕傜礄缁?1.2 閼哄偊绱氶妴?*鐎圭偞绁撮弨顖涘瘮**閿涙氨顑?10 閼哄倹娓剁亸蹇旀瀮娴犺泛褰ч崥?1 閺?segment閿涘苯褰查崝鐘烘祰閿涙盯銆庢惔蹇旀櫛閹扮喐鈧勬弓闁劒绔寸€圭偞绁?閳?閵嗗矂銆庢惔蹇庣瑝閺佸繑鍔呴妴宥堢箹娑撯偓閻愰€涚贩閹诡喗鏋冨锝咃紣閺勫簺鈧?
---

## 7. `zone`

### 7.1 KiCad 10 閻喎鐤勭€瑰本鏆ｇ紒鎾寸€敍鍧凢6P6:12581-12606`閿涘atch 婵夘偄鍘栭敍?
```
	(zone
		(net "GND")
		(layer "F.Cu")
		(uuid "4732ea40-57b8-4e7a-aedb-52fa66d625cc")
		(hatch edge 0.5)
		(priority 1)
		(connect_pads
			(clearance 0.254)
		)
		(min_thickness 0.25)
		(fill yes
			(mode hatch)
			(thermal_gap 0.254)
			(thermal_bridge_width 0.254)
			(island_removal_mode 0)
			(hatch_thickness 0.2032)
			(hatch_gap 0)
			(hatch_orientation 0)
			(hatch_border_algorithm hatch_thickness)
			(hatch_min_hole_area 0.15)
		)
		(polygon
			(pts
				(xy 167.602705 132.6052) (xy 129.399495 132.6052) (xy 129.399495 77.402) (xy 167.602705 77.402)
			)
		)
		(filled_polygon
			(layer "F.Cu")
			(pts
				(xy 166.974826 77.950052) 閳?(xy 130.047195 77.9481) (xy 166.955005 77.9481)
			)
		)
		閳ワ讣绱欓崥灞肩 zone 閸欘垱婀佹径姘唽 filled_polygon閿涘本婀伴崸妤€鍩?16014/16015 閹靛秶绮ㄩ弶鐕傜礆
	)
```

鐟曚胶鍋ｉ敍?- v10 閻?`(net "GND")`閿?*濞屸剝婀?* `(net_name 閳?`閿涙硣9 閸掓瑦妲?`(net 1)` + `(net_name "GND")`閿涘潉StickHub:44062-44063`閿涘鈧?- F6P6 閸?6 娑?zone閿?*2 娑擃亝妲搁柧婊呮瘖 zone**閿涘潉F6P6:12581` 閸?F.Cu閵嗕梗F6P6:14531` 閸?B.Cu閿涘矂鍏樼敮?`(fill yes (mode hatch) 閳?` + `(filled_polygon 閳?`閿涘绱濋崣锕€顦?**4 娑擃亝妲?keepout**閿涘潉F6P6:14395`閵嗕梗14429`閵嗕梗14463`閵嗕梗14497`閿涘矁顫?7.3閿涘鈧?6 娑擃亝鐗遍張顒勨偓鎰瀮娴犲墎绮虹拋锟犲厴閺勵垬鈧? 婢?`(mode hatch)`閵嗗秮鈧柡鈧柨宓嗛崣顏呮箒闁炬粎姣?zone 閹靛秴鍟?`(mode 閳?`閵嗕楷atch 閺勵垵绻栭幍瑙勬緲鐎涙劗娈戝銉ㄥ闁瀚ㄩ敍灞肩瑝閺?v10 瀵搫鍩楅敍娑樼杽娴ｆ挸锝為崗鍛瘻閺傚洦銆傛惔鏃傛阜閻?`(mode 閳?`閿涘牐顫?7.2 鐠囧瓨妲戦敍澶堚偓?- 閹碘偓閺堝鐗遍張?*闁姤鐥呴張?* `(filled_areas_thickness 閳?`閿?6 娑擃亝鏋冩禒鍓佺埠鐠佲€茶礋 0閿涘绱遍懓?v9 閸樼喓鏁撻弬鍥︽韫囧懏婀?`(filled_areas_thickness no)`閿涘潉StickHub:44071`閵嗕梗EuroCard:578`閿涘鈧倽顕╅弰搴ゎ嚉鐎涙顔岄崷?v10 閸欐ü璐熼崣顖炩偓?娑撳秴鍟€閸愭瑣鈧?- 閺傚洦銆傜€?`(fill 閳?` 閻ㄥ嫯顕╅弰搴窗
  > "The `yes` token specifies if the zone should be filled. If not specified, the zone is not filled and no additional attributes are required."
  > "(mode) The only valid fill mode is `hatched`. When not defined, the fill mode is solid."
  閿?https://dev-docs.kicad.org/en/file-formats/sexpr-intro/>閵嗗one Fill Settings閵嗗稄绱?  濞夈劍鍓伴敍姘瀮濡楋絽鍟?`hatched`閿涘本鐗遍張顒€鐤勯梽鍛晸 **`hatch`**閿涙稑鐤勬担鎾筹綖閸忓懏膩瀵?*娑撳秴鍟?* `(mode 閳?`閿涘牐顕氶崘娆愮《閸︺劍婀伴崷?v10 閺嶉攱婀版稉顓熸￥鐎圭偘绶?閳?閵嗗瘉10 鐎圭偘缍嬫繅顐㈠帠閸愭瑦纭堕張顏勬躬閺嶉攱婀版稉顓犫€樼拋銈冣偓宥忕礉娴ｅ棙鏋冨锝堫嚔娑斿妲戠涵顕嗙礆閵?- `(hatch edge 0.5)`閿涙瓪edge` 鐞涖劎銇氶崣顏嗘暰婢舵牗顢嬮搹姘卞殠閿涙矖full` 鐞涖劎銇氶弫鏉戞健閺傛粎鍤庨敍鍧凟uroCard:573`閿涘鈧倻顑囨稉澶夐嚋閸婂吋妲搁弰鍓с仛闂傜绐涢妴?
### 7.2 鐎圭偘缍嬫繅顐㈠帠閿涘澃olid閿涘寮悡褍鍟撳▔鏇礄KiCad 9 閸樼喓鏁撻敍瀹峉tickHub:44061-44082`閿?
```
	(zone
		(net 1)
		(net_name "GND")
		(layer "F.Cu")
		(uuid "04ee1ef8-4bc6-4962-aa1e-b5b891802d7b")
		(hatch edge 0.508)
		(connect_pads yes
			(clearance 0.15)
		)
		(min_thickness 0.15)
		(filled_areas_thickness no)
		(fill yes
			(thermal_gap 0.508)
			(thermal_bridge_width 0.508)
			(smoothing fillet)
			(radius 0.5)
		)
		(polygon
			(pts
				(xy 159.5 108.5) (xy 140.5 108.5) (xy 140.5 79) (xy 159.5 79)
			)
		)
		(filled_polygon
			(layer "F.Cu")
			閳?```
濞夈劍鍓板銈咁槱 `(connect_pads yes (clearance 0.15))` 閳ユ柡鈧?閺傚洦銆傜拠?`connect_pads` 閻?TYPE 閺?`thru_hole_only|full|no`閿涘澃expr-intro閿涘绱濈€圭偤妾?v9 閸?`yes`閿涙矖yes`/`no` 娑?`full`/`no` 閻ㄥ嫬鍙х化姹団偓灞炬弓绾喛顓婚妴宥忕礄閻㈢喐鍨氶崳銊ョ紦鐠侇噯绱伴崣顏勫晸 `(connect_pads (clearance 0.254))`閿涘本鐗遍張顑跨瑢閺傚洦銆傞柈鑺ュ复閸欐绻栫粔宥囨阜閻ｃ儳琚崹瀣畱瑜般垹绱?閳ユ柡鈧?`F6P6:12587-12589`閿涘鈧?
### 7.3 keepout zone閿涘湠iCad 10 閻喎鐤勯崘娆愮《閿涘畭F6P6:14395-14428`閿?
```
	(zone
		(layers "F.Cu" "B.Cu")
		(uuid "2b6e3baf-b3cc-4091-8592-9e6ce13f1287")
		(hatch edge 0.5)
		(connect_pads
			(clearance 0)
		)
		(min_thickness 0.25)
		(keepout
			(tracks not_allowed)
			(vias not_allowed)
			(pads not_allowed)
			(copperpour not_allowed)
			(footprints allowed)
		)
		(placement
			(enabled no)
			(sheetname "")
		)
		(fill
			(thermal_gap 0.5)
			(thermal_bridge_width 0.5)
			(island_removal_mode 0)
		)
		(polygon
			(pts
				(xy 129.314255 77.466435) 閳?(xy 129.310595 77.5036)
			)
		)
	)
```
閸忔娊鏁顔肩磽閿涘澊10 keepout vs 闁炬粎姣?zone閿涘绱?- **濞屸剝婀?* `(net 閳?` / `(net_name 閳?` 鐎涙顔岄敍鍧?0 閻╁瓨甯撮惇浣烘殣閿涙硣9 閼颁礁鍟撳▔鏇熸Ц `(net 0)` + `(net_name "")`閿涘矁顫?`EuroCard:568-599`閿涘鈧?- `(layers 閳?` 閸欘垰鍟撴径姘湴閿涙盯鎽愰惃?zone 閻劌宕熼弫?`(layer 閳?`閵?- `(fill 閳?` 闁?*濞屸剝婀?`yes`**閿涘牅绗夋繅顐㈠帠閿涘绱濇稊鐔哥梾閺?`(mode 閳?`閵?- `(keepout 閳?` 閻?5 娑擃亜鐡欐い鐟版倗閸?`allowed` / `not_allowed`閿涙矖(placement (enabled no) (sheetname ""))` 閹貉冨煑閺勵垰鎯侀崣鍌欑瑢閼奉亜濮╃敮鍐ㄧ湰閵?
zone 閸欘垯浜掓稉鈧▎陇顩惄鏍ь樋鐏炲偊绱癭(layers "F.Cu" "B.Cu")`閿涘牆顦查弫?`layers`閿涘绱濋崡鏇炵湴閺冭泛鍟?`(layer "F.Cu")`閵?
### 7.4 **閸欘亜鍟?outline閵嗕椒绗夐崘?`filled_polygon` 娴兼艾褰傞悽鐔剁矆娑?*閿涘牆鐤勫ù瀣剁礆

閺傚洦銆傞敍?> "The `filled_polygon` token defines the polygons used to fill the zone. **This token will not exist if the zone has not been filled.**"閿涘澃expr-intro閵嗗one Fill Polygons閵嗗稄绱?
鐎圭偞绁撮敍鍫熸拱閺?KiCad 9.0.9 CLI閿涘畭pcb export gerber --layers F.Cu`閿涘绱?
| 鐠囨洟鐛欓弬鍥︽ | 閺傚洣娆㈤崘鍛啇 | F.Cu gerber |
|---|---|---|
| `_probe\min9_zone.kicad_pcb` | zone 閺?`(fill yes 閳?`閵嗕梗(polygon 閳?`閿?*閺?* `filled_polygon` | 閸欘亝婀?1 閺壜よ泲缁捐法娈戦崗澶婃箑缂佹ê鍩楅敍?*濞屸剝婀佹禒璁崇秿 G36/G37 婵夘偄鍘栭崠?*閿涘牊鏋冩禒?606 鐎涙濡敍?|
| `_probe\min9_zone_filled.kicad_pcb` | 閸氬奔绗傞敍灞藉綗閸旂姳绔存稉顏嗙叐瑜?`(filled_polygon (layer "F.Cu") (pts 閳?)` | 閸戣櫣骞?`G36 閳?G37` 閸栧搫鐓欓敍灞藉祮 zone 闁炬粎姣婇敍鍫熸瀮娴?830 鐎涙濡敍?|

**缂佹捁顔?*閿涙瓪filled_polygon` 鐏忚鲸妲搁柧婊呮瘖閸戠姳缍嶉張顒冮煩閿涙稑褰ч崘娆掔枂瀵ゆ挻妞傞敍瀛爄Cad 閹垫挸绱戦崥搴ゎ嚉 zone **濞屸剝婀侀柧?*閿涘牆褰ч弰鍓с仛鏉烆喖绮?閺傛粎鍤庨敍澶涚礉韫囧懘銆忛幍瀣З閵嗗苯锝為崗鍛隘閸╃喆鈧稄绱橮CB 缂傛牞绶崳銊╁櫡閹?`B`閿涘澧犳导姘辨晸閹?`filled_polygon`閵嗕竟iCad **娑撳秳绱?*閸︺劌濮炴潪鑺ユ閼奉亜濮╅柌宥囩暬婵夘偄鍘栭敍鍫滅瑐鏉?gerber 鐎圭偤鐛欓崡鍏呰礋鐠囦焦宓侀敍姘鏉炶В鍟嬬€电厧鍤敍灞炬￥闁炬粣绱氶妴鍌氭礈濮濄倗鏁撻幋鎰珤閼汇儱绗囬張娑欏ⅵ瀵偓閸楀疇顫嗛柧婊呮瘖閿涘苯绻€妞ゆ槒鍤滃鍗炲晸婵?`filled_polygon`閿涙稑鍟撴稉宥呭毉閺夈儱姘ㄩ懓浣哥杽閸︽澘褰ч崘?outline閿涘牊鏋冩禒鏈电矝閸氬牊纭堕敍瀛孯C 娑撳秵濮ら柨娆欑礉娴ｅ棜绶崙鐑樻￥闁炬粣绱氶妴?
---

## 8. Edge.Cuts閿涘牊婢樺鍡礆

### 8.1 閺嶉攱婀伴柌宀€娈戦惇鐔风杽閸愭瑦纭堕敍? 閺?`gr_line` 妫ｆ牕鐔惄姝岀箾閿涘潉F6P6:5065-5104`閿?
```
	(gr_line
		(start 129.501095 77.5036)
		(end 129.501095 132.5036)
		(stroke
			(width 0.05)
			(type solid)
		)
		(layer "Edge.Cuts")
		(uuid "a56da343-b5b8-41d1-9b46-e1a09174981c")
	)
	(gr_line
		(start 129.501095 132.5036)
		(end 167.501095 132.5036)
		閳?	)
	(gr_line
		(start 167.501095 132.5036)
		(end 167.501105 77.5036)
		閳?	)
	(gr_line
		(start 167.501105 77.5036)
		(end 129.501095 77.5036)
		閳?	)
```
閸氬奔绔撮弬鍥︽缁毖勫复閻偓閻?4 閺?`gr_line`閿涘潉F6P6:5105-5144`閿涘妲?`(layer "User.1")` 閻ㄥ嫯顥婃鐗堫攱閿?*娑撳秵妲?*閺夋寧顢?閳ユ柡鈧?閸掋倖鏌囬弶鎸庮攱閸欘亞婀?`(layer "Edge.Cuts")`閵?
### 8.2 閸忚泛鐣犻崥鍫熺《閸忓啰绀岄敍鍫熸拱閹?16 娑擃亝鐗遍張顒傜埠鐠佲槄绱?
| 閺嶉攱婀?| Edge.Cuts 閻╃鍙ч崗鍐 |
|---|---|
| F6P6 / F8P6 / G6U6 / K6T6 / K8T6 / V20xG8 | 閸欘亝婀?4 閺?`gr_line` |
| F8U6 / C6T6 / C8T6-R0 | `gr_line`閿?~18 閺夆槄绱? `gr_arc`/`gr_poly` 缁?|
| C8T6-R1 | `gr_line` 999閵嗕梗gr_circle` 4閵嗕梗gr_arc` 8 |
| 閸忋劑鍎?16 娑?| 閸у洤鎯?`gr_line`/`gr_rect`/`gr_arc`/`gr_circle`/`gr_poly` 娑擃厾娈戞稉鈧粔宥嗗灗婢舵氨顫掗悽銊ょ艾閺夋寧顢?|

閸楃绱?*閺夋寧顢嬮崣顖欎簰閻?`gr_line`閿涘牊娓剁敮姝岊潌閿涘鈧梗gr_rect`閵嗕梗gr_arc`閵嗕梗gr_circle`閵嗕梗gr_poly` 娴犵粯鍓扮紒鍕値閿涘苯褰х憰浣告躬 `Edge.Cuts` 娑撳﹥鐎幋鎰版４閸氬牐鐤嗗鎾扁偓?*

### 8.3 `gr_rect` 閸楁洜瀚担婊勬緲濡楀棴绱欑€圭偞绁撮柅姘崇箖閿?
`_probe\min9_rect.kicad_pcb` 閻?*娑撯偓閺?* `gr_rect` 娴ｆ粍婢樺鍡窗

```
	(gr_rect
		(start 95 95)
		(end 105 105)
		(stroke
			(width 0.1)
			(type solid)
		)
		(fill no)
		(layer "Edge.Cuts")
		(uuid "77777777-7777-4777-8777-777777777777")
	)
```
`kicad-cli pcb drc` 娑撳秴鍟€閹?`invalid_outline`閿涙稒濡告潻娆愭蒋 `gr_rect` 閸掔姵甯€閸氬海鐝涢崚缁樺Г闁挎瑱绱?`[invalid_outline]: 閻絻鐭鹃弶璺ㄦ畱婢舵牗顢嬭ぐ銏㈠Ц閺堝妫舵０?(閸?Edge.Cuts 鐏炲倷绗傞幍鍙ョ瑝閸掓媽绔熷?`閿涘潉_probe\min9_noedge.rpt`閿涘鈧?**缂佹捁顔?*閿涙艾宕熼弶?`gr_rect` 閺勵垰鎮庡▔鏇氱瑬閺堚偓閻礁鐡х粭锔炬畱閺夋寧顢嬬悰銊ㄦ彧閿涘湠iCad 9.0.9 DRC 鐎圭偞绁撮敍澶涚幢4 閺?`gr_line` 閺?KiCad 娴溿倓绨扮紒妯哄煑閺冨墎娈戞禍褍鍤ぐ銏犵础閵?
`gr_rect` 娑旂喎褰叉禒銉ョ敨缂冩垹绮堕敍鍫ユ憪閻喚鐓╄ぐ顫礆閿涙瓪F8U6:3748-3759` 閺?`(layer "B.Cu") (net "GND")` 閻?`gr_rect`閿涘矁顕╅弰?`gr_*` 閸忓啰绀岄崗浣筋啅 `net` 鐎涙顔岄妴?
---

## 9. 閻楀牊婀伴崗鐓庮啇

### 9.1 閻楀牊婀伴崣宄邦嚠閻?
| KiCad | `(version 閳?` | `(generator_version 閳?` | 娓氭繃宓?|
|---|---|---|---|
| 10.x | `20260206` | `"10.0"` | 閺堫兛鎹㈤崝?16 娑擃亝鐗遍張顒婄礉婵?`F6P6:2-4` |
| 9.x | `20241229` | `"9.0"` | `tinytapeout:2-4`閵嗕梗EuroCard:2-4`閿涘湠iCad 9.0.9 閼奉亜鐢敍?|
| 9.x 妫板嫬褰傜敮?| `20241030` | 閳?| `multichannel_mixer-unrouted.kicad_pcb:2` |
| 8.x | `20240108` | `"8.0"` | 婢舵牠鍎撮崗顒€绱戦弬鍥︽閿涘牊婀伴崷鐗堟￥濮濄倗澧楅張顒佺壉閺堫剨绱氶敍?https://github.com/Sosenteam/LoRa-ESP32-Pager/blob/main/LoRaESP32.kicad_pcb>閵?https://git.fosdem.org/video/videobox/src/commit/b4f3d1d24820e272d8dbce317f3e46126a448bf8/pcb/power-board/power_board.kicad_pcb> |
| 7.x / 6.x | 閺堫亞鈥樼拋?| 閳?| 閺堫剙婀撮弮鐘崇壉閺堫剨绱濋張顏呯叀鐠?|

`(version 閳?` 閺勵垬鈧本鐗稿蹇曞閺?= 鐠囥儲鐗稿蹇旀付閸氬簼绔村▎鈥冲綁閺囧娈戦弮銉︽埂閵嗗稄绱濇稉宥嗘Ц鏉烆垯娆㈤悧鍫熸拱閸?閳ユ柡鈧?> "The `version` token attribute defines the board version using the YYYYMMDD date format."閿?https://dev-docs.kicad.org/en/file-formats/sexpr-pcb/>閿?
### 9.2 閸氭垳绗呴崗鐓庮啇閿涘牊鏌?KiCad 鐠囩粯妫弬鍥︽閿涘绱伴弨顖涘瘮

- 鐎圭偞绁撮敍娆縤Cad 9.0.9 閻?`kicad-cli` 閼宠姤顒滅敮绋垮鏉?`20241030` 閻ㄥ嫭婢橀敍鍧刴ultichannel_mixer-unrouted.kicad_pcb`閿涘畭pcb export svg` 闁偓閸戣櫣鐖?0閿涘鈧?- 閺傚洦銆傞敍姘モ偓瀛磆is documents the s-expression board file format for all versions of KiCad from 6.0.閵嗗稄绱檚expr-pcb 瀵偓缁″浄绱氶敍灞藉祮閸氬奔绔存總妤勵嚔濞夋洘妫屾禒?6 閸?10閿涘本妫弬鍥︽閸欘垵顕伴妴?- 閸旂姾娴囬弮褎鏋冩禒璺烘倵 KiCad 娴?*閸︺劋绻氱€涙ɑ妞?*閻劍鏌婇悧鍫熸拱閸欒渹绗岄弬鎵畱閸愭瑦纭堕柌宥呭晸閿涘牅绶ユ俊?v9閳姵10 娴兼碍濡?`(net 1 "GND")` 閺€鐟板晸閹?`(net "GND")`閵嗕焦濡?`fp_text reference` 閺€鐟板晸閹?`(property "Reference" 閳?`閿涘鈧倽绻栨稉鈧悙瑙勬Ц閹恒劍鏌囬敍?*閸忚渹缍嬫潻浣盒╅崝銊ょ稊閺堫亪鈧劙銆嶇€圭偞绁?*閵?
### 9.3 閸氭垳绗傞崗鐓庮啇閿涘牊妫?KiCad 鐠囩粯鏌婇弬鍥︽閿涘绱?*娑撳秵鏁幐?*

**閸忔娊鏁€靛湱鍙庣€圭偤鐛?*閿涘牊婀伴張?KiCad 9.0.9閿涘苯褰ч弨閫涚娑?token閿涘绱?
| 閺傚洣娆?| 閸愬懎顔?| 缂佹挻鐏?|
|---|---|---|
| `_probe\min9.kicad_pcb` | `(version 20241229)` | `pcb export svg` 閳?`Plotted 閳ヮ泦 / `Done.`閿涘矂鈧偓閸戣櫣鐖?**0** |
| `_probe\min9_v10ver.kicad_pcb` | 娑撳簼绗?*鐎瑰苯鍙忛崥灞藉敶鐎?*閿涘奔绮?`(version 20260206)` | `閻絻鐭鹃弶鍨鏉炶棄銇戠拹顧﹂敍鍦攐ard load failed閿涘绱濋柅鈧崙铏圭垳 **3** |

閸氬本鐗遍敍宀€娲块幒銉ф暏閻喎鐤?v10 閺嶉攱婀?`CH32V203F6P6-R0.kicad_pcb` 娑?`kicad-cli pcb drc` 閳?`閻絻鐭鹃弶鍨鏉炶棄銇戠拹顧﹂敍宀勨偓鈧崙铏圭垳 3閵?
**缂佹捁顔?*閿涙瓪(version 閳?` 閺勵垳鈥栭幀褔妫粋?閳ユ柡鈧?閺冄呭 KiCad 閹垫挷绗夊鈧В鏃囧殰瀹歌鲸鏌婇惃鍕瀮娴犺绱欐稉宥呬粵閸撳秴鎮滈崗鐓庮啇閿涘绱遍幆瀹狀唨 KiCad 9 閹垫挸绱戦敍灞界箑妞ょ粯濡?version 闂勫秴鍩?`20241229` 楠炴湹濞囬悽?v9 閸愭瑦纭堕敍鍫熸殶鐎涙缍夌紒婊冨娇閵嗕焦妫?`tenting`閵嗕焦婀?`filled_areas_thickness`閿涘鈧?
### 9.4 缂佹瑧鏁撻幋鎰珤閻ㄥ嫬缂撶拋?
- 閻╊喗鐖?KiCad 10 閳?閸?`(version 20260206)`閵嗕梗(generator_version "10.0")`閵嗕礁鐡х粭锔胯缂冩垹绮堕崥宥冣偓涔?tenting 閳?`閵嗕梗(embedded_fonts no)`閵?- 閻╊喗鐖?KiCad 9 閳?閸?`(version 20241229)`閵嗕梗(generator_version "9.0")`閵嗕梗(net N "閸氬秶袨")` 缂冩垹绮剁悰?+ 閺佹澘鐡у鏇犳暏閵嗕箍ia 娑撳秴鐢?`tenting`閵嗕簝one 鐢?`(filled_areas_thickness no)`閵?- 娑撳秷顩﹂幎?`version` 閸愭瑦鍨氭稉鈧稉顏傗偓灞炬弓閺夈儲妫╅張鐔粹偓宥嗘降"鐠?閸忕厧顔?閳ユ柡鈧?9.3 瀹歌尪鐦夐弰搴濈窗閻╁瓨甯撮幏鎺旂卜閸旂姾娴囬妴?
---

## 10. 閺堚偓鐏忓繐褰查幍鎾崇磻閺傚洣娆?
### 10.1 闂堛垹鎮?KiCad 10閿涘潉version 20260206`閿涘鈧柡鈧梹甯归懡鎰舶閻㈢喐鍨氶崳?
```
(kicad_pcb
	(version 20260206) (generator "my-tool") (generator_version "1.0")
	(general (thickness 1.6))
	(paper "A4")
	(layers (0 "F.Cu" signal) (2 "B.Cu" signal) (1 "F.Mask" user) (3 "B.Mask" user) (5 "F.SilkS" user "F.Silkscreen") (25 "Edge.Cuts" user))
	(setup (pad_to_mask_clearance 0))
	(footprint "gen:R_0603"
		(layer "F.Cu") (uuid "11111111-1111-4111-8111-111111111111") (at 100 100)
		(attr smd)
		(property "Reference" "R1" (at 0 -2) (layer "F.SilkS") (effects (font (size 1 1))))
		(pad "1" smd roundrect (at 0 0) (size 1 1) (layers "F.Cu" "F.Mask" "F.Paste") (roundrect_rratio 0.25) (net "GND") (uuid "22222222-2222-4222-8222-222222222222"))
	)
	(gr_rect (start 95 95) (end 105 105) (stroke (width 0.1) (type solid)) (fill no) (layer "Edge.Cuts") (uuid "77777777-7777-4777-8777-777777777777"))
	(segment (start 100 100) (end 100.8 100) (width 0.25) (layer "F.Cu") (net "GND") (uuid "88888888-8888-4888-8888-888888888888"))
	(embedded_fonts no)
)
```
閿?6 鐞涘被鈧倸鎯?1 娑擃亞鍓ㄩ惄妯糕偓? 閺壜よ泲缁捐￥鈧? 娑擃亝婢樺鍡愨偓鍌︾礆

**娓氭繃宓侀敍鍫モ偓鎰般€嶉敍?*閿?- 妤犮劍鐏︽稉搴ㄣ€庢惔蹇ョ窗缁?1 閼哄倸鐤勫ù瀣€庢惔蹇ョ幢`embedded_fonts no` 娴ｅ秶鐤嗛崣鏍殰 `F6P6:16016`閵?- `layers`閿涙艾褰囬懛?`F6P6:10-35` 閻ㄥ嫬鐡欓梿鍡礄`F.Cu`/`B.Cu`/`F.Mask`/`B.Mask`/`F.SilkS`/`Edge.Cuts`閿涘绱濈仦鍌氬娇鐟欏嫬鍨憴?3.3閵?- `footprint` / `property` / `pad`閿涙氨绮ㄩ弸鍕絿閼?`F6P6:267-396`閿涘潉CHXXX:0603`閿涘绱濋幎?`(net "VCC")` 閹广垺鍨?`(net "GND")`閵?- `segment`閿涙氨绮ㄩ弸鍕絿閼?`F6P6:5733-5740`閵?- `gr_rect` 閺夋寧顢嬮敍姝歮in9_rect` 鐎圭偞绁撮敍?.3閿涘绱盽gr_rect` 鐎涙顔屾い鍝勭碍閸欐牞鍤?`V208C:443-453`閵?- 缁岃櫣娅?閹广垼顢戦敍姘讲娴犵粯鍓伴崢瀣級閿?0.2 鐎圭偞绁撮敍澶涚礉閸ョ姵顒濇稉濠囨桨閹跺﹤顦挎稉?token 閺€鍙ョ鐞涘本妲哥€瑰鍙忛惃鍕┾偓?
**妤犲矁鐦夐悩鑸碘偓渚婄礄闁插秷顩﹂敍?*閿?- 鐠囥儲鏋冩禒鍓佹畱 **v9 鐎涱亞鏁撻悧?*閿涘牆鎮撶紒鎾寸€敍灞藉涧閹?version 閹广垺鍨?`20241229`閵嗕礁濮炴稉?`(net 0 "")`/`(net 1 "GND")` 缂冩垹绮剁悰銊ｂ偓浣哄墾閻╂ê鍟?`(net 1 "GND")`閵嗕浇铔嬬痪鍨晸 `(net 1)`閿?*瀹告彃婀張顒佹簚 KiCad 9.0.9 鐎圭偠绐囬柅姘崇箖**閿涙瓪pcb drc` 閺?error閿涘奔绮?2 閺?warning閿涘潉track_dangling` 閹剛鈹栫挧鎵殠閵嗕梗lib_footprint_issues` 缂?`gen` 鎼存搫绱氶敍娌梡cb export svg` 闁偓閸戣櫣鐖?0閵嗗倽顫?`_probe\min9_compact.kicad_pcb` / `_probe\min9_compact.rpt`閵?- 娑撳﹪娼版潻娆庨嚋 **v10 閻楀牊婀伴張顏囶潶娴犺缍嶇憴锝嗙€介崳銊ョ杽濞?*閿涘牊婀伴張鍝勫涧閺?KiCad 9閿?.3 瀹歌尪鐦夐弰?9.0.9 娴兼艾娲滈悧鍫熸拱閸欓娲块幒銉﹀珕缂佹繂濮炴潪鏂ょ礆閵嗗倸鐣犻弰顖氼嚠姒?v10 閻喎鐤勯弽閿嬫拱闁劕鐡у▓鍨€柅鐘垫畱閿?*缂佹挻鐎▽鈩冩箒鐎圭偞绁寸拠浣瑰祦**閿涘苯鐫橀妴灞惧瘻閺嶉攱婀伴弸鍕偓鐙呯礉閺堫亜鐤勫ù瀣ㄢ偓宥冣偓?
### 10.2 闂堛垹鎮?KiCad 9閿涘潉version 20241229`閿涘鈧柡鈧柨鍑＄€圭偞绁撮崣顖涘ⅵ瀵偓閿涘奔缍旀稉鍝勫幑鎼?
```
(kicad_pcb
	(version 20241229) (generator "my-tool") (generator_version "1.0")
	(general (thickness 1.6))
	(paper "A4")
	(layers (0 "F.Cu" signal) (2 "B.Cu" signal) (1 "F.Mask" user) (3 "B.Mask" user) (5 "F.SilkS" user) (25 "Edge.Cuts" user))
	(setup (pad_to_mask_clearance 0))
	(net 0 "")
	(net 1 "GND")
	(footprint "gen:R_0603"
		(layer "F.Cu") (uuid "11111111-1111-4111-8111-111111111111") (at 100 100)
		(attr smd)
		(property "Reference" "R1" (at 0 -2) (layer "F.SilkS") (effects (font (size 1 1))))
		(pad "1" smd roundrect (at 0 0) (size 1 1) (layers "F.Cu" "F.Mask" "F.Paste") (roundrect_rratio 0.25) (net 1 "GND") (uuid "22222222-2222-4222-8222-222222222222"))
	)
	(gr_rect (start 95 95) (end 105 105) (stroke (width 0.1) (type solid)) (fill no) (layer "Edge.Cuts") (uuid "77777777-7777-4777-8777-777777777777"))
	(segment (start 100 100) (end 100.8 100) (width 0.25) (layer "F.Cu") (net 1) (uuid "88888888-8888-4888-8888-888888888888"))
)
```
**鐎圭偞绁寸紒鎾寸亯**閿涙瓪kicad-cli pcb drc` 閸旂姾娴囬幋鎰閿? error / 2 warning閿涘绱漙pcb export svg` 闁偓閸戣櫣鐖?0閵?
### 10.3 娑撹桨绮堟稊鍫ｇ箹娴滄稑鐡у▓鍨Ц閵嗗苯绻€闂団偓閵嗗秶娈?
| 鐎涙顔?| 韫囧懘娓堕幀?| 娓氭繃宓?|
|---|---|---|
| `version`/`generator` | 韫囧懘娓堕敍鍫㈩儑娑撯偓娑?token 韫囧懘銆忛弰?`kicad_pcb`閿?| dev-docs sexpr-pcb閵嗗瓛eader Section閵?|
| `general`/`layers`/`setup` | 閺傚洦銆傜粔鏉跨箑闂団偓 | 閸氬奔绗傞妴瀛廵neral / Layers / Setup Section閵?|
| `paper` | 閺傚洦銆傜粔鏉跨箑闂団偓閿涙稑鐤勫ù瀣弓閸楁洜瀚崚鐘崇ゴ 閳?娣囨繄鏆€ | 閸氬奔绗傞妴瀛璦ge Section閵?|
| 閻掑﹦娲?`(net 閳?` | 閺傚洦銆傚▔銊╁櫞缁?optional閿涘奔绲剧拠顓熺《濡剝婢橀張顏勫閺傝瀚崣鍑ょ幢鐎圭偞绁撮張顏勫灩濞?| sexpr-intro閵嗗瓗ootprint Pad閵嗗秵鏁?15 |
| `uuid` | 鐎电钖勯惃?`uuid` 閸︺劍鐗遍張顑胯厬閹粯妲搁崘娆忓毉閿?*鐎圭偞绁?*閿涙瓪property` 缂?`uuid` 娑撳秴濂栭崫宥呭鏉炴枻绱檂_probe\min9_compact.kicad_pcb` 閻?Reference property 閺?uuid閿涘瓕RC 闁俺绻冮敍澶涚幢閸忚泛鐣犵€电钖勯敍鍫㈠墾閻?鐠ф壆鍤?鐏忎浇顥婇敍澶屾畱 `uuid` 閺堫亜鍨瑰ù?| `F6P6:287`閿涘湩eference property 鐢?uuid 閻ㄥ嫭鐗遍張顒婄礆娑?`_probe\min9_compact.kicad_pcb`閿涘牊妫?uuid 鐎圭偞绁撮柅姘崇箖閿?|
| `embedded_fonts no` | v10 閺嶉攱婀伴崶鍝勭暰閸︺劍婀亸鎾呯幢閸掔娀娅庨弰顖氭儊娴犲秴褰查崝鐘烘祰**閺堫亞鈥樼拋?* | `F6P6:16016` |

---

## 11. 閻㈢喐鍨氶崳銊ㄦ儰閸︾増绔婚崡鏇礄娴犲孩鐗遍張顒€缍婄痪绛圭礉閸欘垳娲块幒銉ョ秼閼奉亝顥呯悰顭掔礆

1. 婢舵挳鍎?4 鐞?+ `general` + `paper` + `layers` + `setup` 妞ゅ搫绨崶鍝勭暰閿涘牏顑?1 閼哄偊绱氶妴?2. 閹碘偓閺堝鏆辨惔锔炬暏 mm閿涘本娓舵径?6 娴ｅ秴鐨弫甯礉缁備焦顒涢幐鍥ㄦ殶鐠佺増纭堕敍灞藉箵閹哄鐔梾?0閿涘牏顑?2 閼哄偊绱氶妴?3. 鐏炲倸褰块敍姘舵憪鐏炲倸浼撻弫甯礄F=0, B=2, InK=2K+2閿涘绱濋幎鈧張顖氱湴婵傚洦鏆熼敍鍫ｃ€冪憴?3.3閿涘绱盽User.N = 37+2N`閵?4. 缂冩垹绮堕敍姝?0 閸欘亝婀侀崥宥呯摟 `(net "NAME")`閿涙稑鎮曠€涙鍣烽惃?`/`閵嗕梗+`閵嗕梗-`閵嗕焦瀚崣椋庣搼閸樼喐鐗遍弨鎹愮箻閸欏苯绱╅崣鍑ょ礄`F8U6:4662`閵嗕梗V208C` 閻?`"+5V"`閿涘鈧?5. 鐏忎浇顥婇崘鍛閺堝娼楅弽鍥╂祲鐎电懓鐨濈憗鍛斧閻愮櫢绱遍弶璺ㄩ獓鐎电钖勯悽銊х卜鐎电懓娼楅弽鍥モ偓?6. 濮ｅ繋閲滅€电钖勯柈鍊燁洣 `(uuid "閳?)`閿涘澊4閿?6 鐎涙顑佺敮锕佺箾鐎涙顑侀敍澶堚偓?7. 濮ｅ繋閲滅亸浣筋棅閺堫偄鐔?`(embedded_fonts no)`閿涙稒鏆ｉ弶鎸庢汞鐏?`(embedded_fonts no)`閵?8. 閺夋寧顢嬮敍姝欵dge.Cuts` 娑撳﹪妫撮崥鍫幢娑撯偓閺?`gr_rect` 閹?4 閺?`gr_line` 閸у洤褰查敍?.3 鐎圭偞绁撮敍澶堚偓?9. zone 閹偨鈧本澧﹀鈧崡瀹狀潌闁炬嚎鈧秴绻€妞よ鍟?`filled_polygon`閿?.4 鐎圭偞绁撮敍澶堚偓?10. 閹啿鍚嬬€硅妫悧?KiCad閿涙ersion 闂勫秶楠?+ 缂冩垹绮堕崣宄板晸濞夋洩绱?.4閿涘鈧?
---

## 12. 閵嗗本婀涵顔款吇閵嗗秵绔婚崡?
1. **KiCad 7 / 6 閻?`(version 閳?` 閸忚渹缍嬮弫鏉库偓?*閳ユ柡鈧梹婀伴崷鐗堟￥閺嶉攱婀伴敍灞炬弓閺屻儴鐦夐敍?.x = `20240108` 閺勵垯绮犳径鏍劥閸忣剙绱戦弬鍥︽绾喛顓婚惃鍕剁礆閵?2. **v10 鐎圭偘缍嬫繅顐㈠帠閿涘澃olid閿涘one 閻ㄥ嫮鈥橀崚鍥у晸濞?*閳ユ柡鈧?6 娑?v10 閺嶉攱婀伴柌灞惧閺?*闁炬粎姣?* zone 闁姤妲?`(mode hatch)`閿涙稒鏋冨锝堫嚛閵嗗ode 娑撳秴鍟撻崡?solid閵嗗稄绱濇担鍡樻拱閸︾増妫?v10 solid 閺嶉攱婀伴崣顖氼嚠閻撗佲偓?3. **`(mode hatched)` 鏉╂ɑ妲?`(mode hatch)`**閳ユ柡鈧梹鏋冨锝呭晸 `hatched`閿涘本鐗遍張顒€鍟?`hatch`閿涙稖袙閺嬫劕娅掗弰顖氭儊娑撱倛鈧懘鍏橀幒銉ュ綀閺堫亪鐛欑拠浣碘偓?4. **v10 閺勵垰鎯佹禒宥嗗复閸?v9 閻?keepout 閸愭瑦纭?*閿涘潉(net 0)` + `(net_name "")`閿涘鈧柡鈧敊10 鐎圭偤妾潏鎾冲毉瀹稿弶鏁兼稉铏规阜閻?net 鐎涙顔岄敍?.3閿涘绱濇担鍡樻＋閸愭瑦纭堕弰顖氭儊鐞?v10 鐟欙絾鐎介崳銊ュ悑鐎硅婀宀冪槈閵?5. **v10 `(connect_pads yes 閳?` 娑擃厾娈?`yes` 鐠囶厺绠?*閳ユ柡鈧梹鏋冨锝呯暰娑斿娈戠猾璇茬€烽弰?`thru_hole_only|full|no`閿涘本鐗遍張?v9 閸?`yes`閿涘奔绨╅懓鍛嚠鎼存柨鍙х化缁樻弓绾喛顓婚妴?6. **缁岃櫣缍夌紒婊呭墾閻?`(net "")` 閻ㄥ嫮鈥橀崚鍥у晸濞?*閳ユ柡鈧梹鐗遍張顑胯厬娑撳秴鐡ㄩ崷銊р敄缂冩垹绮堕悞濠勬磸鐎圭偘绶ラ妴?7. **閻╂彃鐡?瀵邦喖鐡?via 閻?`blind`/`micro` token 娴ｅ秶鐤?*閳ユ柡鈧梹婀伴崷鐗堢壉閺堫剙褰ч張澶愨偓姘摕 via閿涙稐绶烽幑顔芥瀮濡楋絻鈧瘉ia 閻ㄥ嫮顑囨稉鈧稉顏勫讲闁?token 閺勵垳琚崹瀣ㄢ偓宥勭稻閺堫亜鐤勫ù瀣ㄢ偓?8. **`(attr 閳?` 鐞氼偄鍨归梽銈呮倵 v10 閺勵垰鎯佹禒宥堝厴濮濓絽鐖堕崝鐘烘祰/DRC**閳ユ柡鈧敊10 閺嶉攱婀伴柈鑺ョ梾閺?`attr`閿涘奔绲鹃幋鎴炵梾閺堝浠涢妴灞炬箒/閺?attr閵嗗秶娈戠€靛湱鍙庣€圭偤鐛欓敍鍫熸拱閺?9.0.9 娑撳秷鍏樼拠?v10閿涘鈧?9. **`embedded_fonts no` 閺勵垰鎯侀崣顖滄阜**閳ユ柡鈧梹婀崑姘灩濞村鈧?10. **v10 閺傚洣娆㈤崷銊︽拱閺?KiCad 10 娑撳﹦娈戠€圭偠绐囩紒鎾寸亯**閳ユ柡鈧梹婀伴張鍝勫涧閺?9.0.9閿涘瞼顑?10.1 閼哄倻娈戦張鈧亸蹇旀瀮娴犺埖婀紒蹇庢崲娴?v10 鐟欙絾鐎介崳銊╃崣鐠囦降鈧?11. **閺冄勬瀮娴犳儼顫﹂弬鎵閸旂姾娴囬崥搴ｆ畱閸忚渹缍嬫潻浣盒╅弨鐟板晸妞?*閿涘牆鎽㈡禍?token 娴兼俺顫﹂柌宥呭晸閿涘鈧柡鈧柨褰ф宀冪槈娴滃棎鈧矁鍏橀崝鐘烘祰閵嗗稄绱濋張顏堚偓鎰般€嶅В鏂款嚠閸愭瑥娲栫紒鎾寸亯閵?12. **`(paper 閳?`閵嗕胶鍓ㄩ惄?`(net 閳?`閵嗕焦婢樼痪褍顕挒?`(uuid 閳?` 閻ㄥ嫬绻€闂団偓閹?*閳ユ柡鈧梹瀵滈弬鍥ㄣ€傞崚銈嗘焽娑撳搫绻€闂団偓/閸欘垶鈧绱濇担鍡樻弓閸嬫哎鈧苯鍨归幒澶夌窗娑撳秳绱伴崝鐘烘祰婢惰精瑙﹂妴宥囨畱鐎靛湱鍙庣€圭偤鐛欓敍鍧刧r_rect` 閺夋寧顢嬮妴涔illed_polygon`閵嗕梗property` 閻?`uuid` 娑撳銆嶉崑姘啊鐎靛湱鍙庣€圭偤鐛欓敍姝歮in9_rect`/`min9_noedge`/`min9_zone*`/`min9_compact`閿涘鈧?
---

## 13. 闂勫嫸绱伴張顒侇偧鐎圭偞绁存禍褏鏁撻惃鍕閺冭埖鏋冩禒璁圭礄閸у洣缍呮禍?`D:\DSH PCB\skill-src\research\_probe\`閿?
| 閺傚洣娆?| 閻劑鈧?| 缂佹挻鐏?|
|---|---|---|
| `min9.kicad_pcb` | 婢舵俺顢戠紓鈺勭箻閻?v9 閺堚偓鐏忓繑婢?| 閸旂姾娴?DRC 闁俺绻?|
| `min9_compact.kicad_pcb` | 閸樺缂夌粚铏规閻楀牞绱?0.2閿?| 閸旂姾娴?DRC 闁俺绻?|
| `min9_rect.kicad_pcb` | 閸?`gr_rect` 閺夋寧顢?| 闁俺绻冮敍灞炬￥ `invalid_outline` |
| `min9_noedge.kicad_pcb` | 閸掔姵甯€閺夋寧顢?| 閹?`invalid_outline` |
| `min9_v10ver.kicad_pcb` | 娴犲懏濡?version 閺€瑙勫灇 20260206 | **閸旂姾娴囨径杈Е閿涘潒xit 3閿?* |
| `min9_zone.kicad_pcb` / `min9_zone_filled.kicad_pcb` | 閺?閺?`filled_polygon` | gerber 閺冪娀鎽?/ 閺?G36-G37 闁炬粌灏?|
| `gerb\*.gbr` | 娑撳﹨鍫?gerber 鏉堟挸鍤?| 鐟?7.4 |
| `*.rpt` | DRC 閹躲儱鎲?| 鐟?8.3 / 10 |

---

# 闄勫綍 A - 鐢ㄧ湡瀹?KiCad 9.0.9 澶嶆牳寰楀埌鐨勪簨瀹烇紙鏈?skill 浣滆€呯殑瀹炴祴锛?
涓婇潰鍚勮妭鏉ヨ嚜鏍锋湰鏂囦欢涓?dev-docs銆備互涓嬪洓鏉℃槸鍦ㄦ湰鏈?`D:\KiCad\bin\kicad-cli.exe`锛?.0.9锛?涓婂鐢熸垚鏂囦欢璺?`pcb drc` / `pcb export svg` 澶嶆牳寰楀埌鐨勶紝涓?鐪嬭捣鏉ュ"鐨勫疄鐜扮洿鎺ュ啿绐侊紝
鍥犳鍐欒繘 skill 浣滀负纭害鏉熴€?
## A.1 鐒婄洏鐨?`(at x y angle)` 鏄?*娣峰悎鍧愭爣绯?*

- 浣嶇疆 `x y`锛氬皝瑁呰嚜韬?*鏈棆杞?*鐨勫眬閮ㄥ潗鏍囥€?- 瑙掑害 `angle`锛氳鐒婄洏鍦ㄦ澘闈笂鐨?*缁濆瑙掑害**锛宲cbnew 鍐欐枃浠舵椂宸茬粡鎶婂皝瑁呮棆杞悎骞惰繘鍘讳簡銆?
璇佹嵁锛歚CH32V203F6P6-R0.kicad_pcb:95` 灏佽 `(at 148.153495 112.8836 90)`锛?鍏剁剨鐩?`:252` 鍐欑殑鏄?`(at 0 0 90)`銆乣:259` 鍐?`(at 1.54 0 90)`锛氫綅缃粛鏄眬閮ㄦ湭鏃嬭浆鐨?1.54 mm 闂磋窛锛岃搴﹀嵈鏄?90锛堢瓑浜庡皝瑁呰搴︼級锛岃€屼笉鏄浉瀵硅搴?0銆?
鍚庢灉锛氬鏋滅敓鎴愬櫒鎶?*鐩稿瑙掑害**鍐欒繘鍘伙紙`(at 1.54 0 0)`锛夛紝KiCad 浼氭妸杩欎釜鐒婄洏鎸夊叾瀛樺偍瑙掑害
0 鐢绘垚鏈棆杞殑鐭╁舰锛屼簬鏄?鎴戞寜鏃嬭浆绠楀嚭鐨勮蛋绾?涓?KiCad 鐪嬪埌鐨勭剨鐩?鏂瑰悜宸?90掳銆?瀹炴祴琛ㄧ幇锛氫竴鏉℃寜 0.25 mm 闂磋窛甯冨嚭鐨?GND 璧扮嚎涓?1206 鐢垫劅鐒婄洏閲嶅彔锛?`pcbkit` 鑷繁鐨?DRC 鍏ㄧ豢锛孠iCad 鎶?`[shorting_items] 鐭矾浜嗕袱涓笉鍚岀綉缁滅殑椤圭洰`銆?淇鍓嶅悗锛歚shorting_items` 1 鈫?0锛宍solder_mask_bridge` 1 鈫?0锛宍clearance` 4 鈫?0銆?
## A.2 `filled_polygon` 鏄?涓€涓矝涓€涓杈瑰舰"锛屼笉鏄?涓€鍧椾竴鍧?

KiCad 鎶?zone 鐨勬瘡涓?`filled_polygon` 褰撴垚鐙珛鐨勯摐宀涳紱鐩搁偦鐭╁舰鍗充娇鍏辫竟涔熶笉浼氬悎骞躲€?鐢ㄤ笁涓灏剧浉鎺ョ殑鐭╁舰鍋氬鐓у疄楠岋細`[isolated_copper]` 鎶ヤ簡 2 鏉°€乣[unconnected_items]` 0 鏉★紝
璇存槑瀹冪‘瀹炴妸瀹冧滑褰?3 涓璞＄湅銆傛妸 40脳30 mm 鏉跨殑閾洪摐鎸?0.15 mm 鏍呮牸鎷嗘垚 342 涓煩褰㈠啓鍏ワ紝
KiCad 鎶ュ憡 `isolated_copper` 199 鏉°€乣unconnected_items` 6 鏉★紱`pcbkit` 鑷繁鐨勮繛閫氭€ф鏌?锛堢煩褰㈠叡杈瑰嵆瑙嗕负杩為€氾級鏄?0 鏉?鈥斺€?涓よ€呭"杩為€?鐨勫畾涔変笉鍚屻€?
缁撹锛?*鏍呮牸閾洪摐涓嶈兘鐩存帴褰撲綔 KiCad 鐨?`filled_polygon`**銆傝涔堟寜鐪熷疄宀涜疆寤擄紙鍚瓟锛夌敓鎴愶紝
瑕佷箞鍙啓 zone 澶栨璁?KiCad 鑷繁濉紙鎵撳紑鍚庢寜 B锛夈€俿kill 閲岀殑澶勭悊鏂瑰紡锛?
- `pcbkit` 鑷繁鐨勯摵閾滃嚑浣曠敤浜?**Gerber / 棰勮 / 鑷**锛岃繖閮ㄥ垎鏄嚜娲界殑銆?- 鐢熸垚鐨?`.kicad_pcb` 榛樿**鍏ㄥ竷绾裤€佷笉閾洪摐**锛堢ず渚?`buck_3v3.json` 鍗冲姝わ級锛屽洜姝ゅ湪鐪熷疄
  KiCad DRC 涓嬫槸 0 error銆?- 闇€瑕佸湴骞抽潰鏃讹紝鐢?`"pour": [{...}]` 鎵撳紑锛屽苟鏄庣‘鍛婄煡鐢ㄦ埛锛氳繖浠芥枃浠堕噷鐨勯摵閾滈渶瑕佸湪 KiCad
  閲屾寜 B 閲嶅～鎵嶇畻鏉冨▉锛沗pcbkit fab` 鍑虹殑 Gerber 宸茬粡鍚摵閾溿€?
## A.3 鍢夌珛鍒?JLC 鐨?0.1 mm 涓嶆槸 KiCad 榛樿鍊?
涓嶅甫 `.kicad_pro` 鐨勬澘瀛愶紝KiCad 鐢ㄥ唴缃粯璁ょ害鏉燂細闂磋窛 0.2 mm銆佽繃瀛?0.5/0.3 mm銆?鏈€灏忕嚎瀹?0.2 mm銆傛寜 0.1 mm 闂磋窛銆?.45/0.2 mm 杩囧瓟鐢熸垚鐨勬澘瀛愪細琚?**KiCad DRC** 鍒や负杩濊锛?铏界劧鍢夌珛鍒涘畬鍏ㄨ兘鍋氥€傛墍浠?`pcbkit` 鐨勮璁″€煎彇 0.2 mm 闂磋窛 + 0.6/0.3 mm 杩囧瓟锛?鏃㈠湪宸ヨ壓绐楀彛鍐咃紝鍙堝拰 KiCad 榛樿涓€鑷达紝`.kicad_pcb` 鍗曠嫭鎵撳紑涔熻兘杩?DRC銆?
## A.4 12 鏉?`lib_footprint_issues` 鏄幆澧冮棶棰橈紝涓嶆槸鏂囦欢闂

`kicad-cli pcb drc` 鎶?`褰撳墠閰嶇疆涓嶅寘鍚皝瑁呭簱 'Resistor_SMD'` 涔嬬被锛屾槸鍥犱负鏈楠岃瘉鎶?`KICAD_CONFIG_HOME` 鎸囧悜浜嗕竴涓┖鐩綍锛屾病鏈?`fp-lib-table`銆傛甯稿畨瑁呯殑 KiCad 鑷甫杩欎簺搴撱€?鍒ゆ柇鏂规硶锛氱湅璀﹀憡閲岀殑搴撳悕鏄笉鏄爣鍑嗗簱锛坄Resistor_SMD` / `Package_SO` / ...锛夆€斺€?鏄爣鍑嗗簱璇存槑鍙槸娌￠厤缃紱鏄?`pcbkit` 涔嬬被鑷€犲簱鍚嶏紝璇存槑灏佽 id 鍐欓敊浜嗐€
## A.5 pcbnew 的 Python 绑定有个坑：`PCB_VIA.GetWidth()` 会永久阻塞

在 KiCad 9.0.9 的绑定里对 `PCB_VIA` 调 `GetWidth()`（以及紧随其后的
`GetDrillValue()`）会让进程挂死，同一脚本里 `GetPosition()` / `GetNetname()` 正常。
`pcbkit verify` 的探针因此只取过孔的坐标和网络，不取尺寸 —— 尺寸由 `kicad-cli pcb drc`
和 pcbkit 自己的 DRC 负责。以后要读孔径，改用 `pcbnew.PCB_TRACK.GetWidth(via)` 或
`via.GetDrill()`，别直接调。