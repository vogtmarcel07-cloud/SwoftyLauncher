import sys; sys.path.insert(0,'E:/F1LAB_C/SL_pr_l2-s5p_work/rresults')
from _mk import build
R='RAISE';N='RENAME'
fl='Float conversion arg handler (%e/%f/%g/%a family): sets flag 0x10, default precision 6 (13 for a/A), g with 0 -> 1, fetches the double vararg, formats into the field buffer (+0x50 or heap +0x458, extra 0x15d bytes) via 0x14536a0e0 with the spec char, applies # flag zero fix and strips leading sign (sets flag 0x40), inf/nan collapse to %s, stores text length at +0x48; uses Ne_Crt_LocaleUpdate_Init.'
sc='Printf %n handler: pops the pointer vararg, checks 0x14536b348 (else EINVAL 0x16 via Ne_Crt_InvalidParameter), stores the number of characters written so far (ctx+0x20) as char/short/int/long long by size code at +0x34, sets flag +0x38. Printf, not scanf.'
iw='Integer conversion for the wide printf: fetches the 1/2/4/8-byte vararg by size code (+0x34), sign-extends when signed flag bit4 set and negates with sign flag 0x40, precision handling via Ne_Crt_Printf_ReserveBuffer, clears # flag for zero, marks wide text (+0x4c=1), calls two digit emitters (64-bit / 32-bit), prepends a 2-byte 0 for octal # flag; invalid size -> EINVAL.'
ia='Integer conversion for the narrow printf: fetches the 1/2/4/8-byte vararg by size code (+0x34), sign-extends when signed flag bit4 set and negates with sign flag 0x40, precision handling via 0x145333ee8, clears # flag for zero, marks narrow text (+0x4c=0), calls 64-bit or 32-bit digit emitter, prepends a 1-byte 0 for octal # flag; invalid size -> EINVAL.'
d={
'0x14533015c':(R,None,'Wide printf field emitter: switch on conversion char (d i u o x X p c C s S Z e f g a A n) dispatching to FetchIntegerArgAndFormat, FormatIntegerWide_*, FormatFloat_145330874, FormatWideChar_145330620, EmitNullString (%Z), Scanf_StoreIntArg (%n), then builds sign / 0x prefix, pads with Ne_Crt_Printf_WriteWchar, writes text via WriteWcharRun or mbtowc loop. Callers 0x14532fc4c, 0x14532ffac.'),
'0x145330620':(R,None,'Wide-printf %c/%C: pops vararg, if 0x145333f90 says wide takes the wchar directly else converts the byte via Ne_Crt_Mbtowc_Locale into the field buffer; sets length 1, text ptr +0x40/+0x40 ... (+0x40 text), flag +0x4c=1, error flag +0x38 on conversion failure.'),
'0x1453306e4':(N,'Ne_Crt_Printf_FormatCountedStringArg_Z_1453306e4','Case Z of the wide printf: arg points to a counted-string struct (ushort length at +0, buffer pointer at +8); null struct or null buffer gives "(null)" (len 6, text 0x145494d50), else text=buffer and length (halved when 0x145333f90 says wide, flag +0x4c=1); returns 1. Not a plain null-string emitter.'),
'0x145330874':(R,None,fl),
'0x145330adc':(N,'Ne_Crt_Printf_StoreCharCountArg_145330adc',sc),
'0x14533104c':(N,'Ne_Crt_Printf_ParseWidthPrecisionNumber','Runs Ne_Crt_StrToUl_Core(locale ctx, &cursor, base 10) from the format cursor (param_1+0x10, minus one) and stores the parsed number in *param_2; keeps the cursor update only if no error (ctx+0x30 clear or errno != 0x22) and the cursor advanced, restoring errno. Digit parser for width/precision, not a formatter. Caller state machine 0x145330cb0.'),
'0x1453310dc':(R,None,'Narrow printf length-modifier parser (F, N, I, I32, I64, L, T, h, hh, j, l, ll, t, w, z; code in +0x34) with inlined field emit tail (FormatIntegerArg_B/_145334c00/_145334e04, FormatFloat_145331888, ConvertWcharToMb, FetchStringArg_B, Scanf_StoreIntArg) for the F/N case; caller state machine 0x145330cb0.'),
'0x145331264':(R,None,'Narrow printf field emitter: switch on conversion char at +0x39 (d i u o x X p s S c C Z a A e f g n) dispatching to FormatIntegerArg_*, FormatFloat_145331888, FetchStringArg_B, ConvertWcharToMb, Scanf_StoreIntArg, then emits sign, 0x prefix, left/zero padding and text (wctomb loop for wide text). Callers 0x145330cb0, 0x1453310dc.'),
'0x14533169c':(N,'Ne_Crt_Printf_FormatCharArg_14533169c','Fetches the next vararg for %c/%C: size code 2 (h) or narrow selection copies one byte into the field buffer (+0x50 or heap +0x458) with length 1, else Ne_Crt_WctombSL converts the wchar (buffer 0x200 or heap size/2), error flag +0x38; sets text ptr +0x40. Same code as 0x14532f558.'),
'0x1453317ec':(R,None,'String arg handler: pops the pointer vararg, precision -1 -> INT_MAX, narrow case substitutes "(null)" (0x145494d50) and measures length with 0x14535e868, wide case substitutes L"(null)" (0x1455c7370), sets +0x4c=1 and uses 0x14535e690; stores length at +0x48.'),
'0x145331888':(R,None,fl),
'0x145331adc':(N,'Ne_Crt_Printf_StoreCharCountArg_145331adc',sc),
'0x145332be8':(R,None,'Appends param_3 wide chars to the sprintf-style output buffer record (cur ptr, end ptr, count) clamped to remaining space via Ne_Crt_Memcpy, advances pointers, updates *param_4 (adds count, or -1 on overflow when not in count-only mode); no space and not count-only -> -1.'),
'0x14533360c':(R,None,'Wide-printf %c/%C (twin of 0x145330620): pops vararg, takes the wchar directly if 0x145333f90 says wide else Ne_Crt_Mbtowc_Locale of the byte, length 1, flag +0x4c=1, error flag +0x38 on failure.'),
'0x1453336d0':(N,'Ne_Crt_Printf_FormatCountedStringArg_Z_1453336d0','Same body as 0x1453306e4: arg is a counted-string struct (ushort length +0, buffer ptr +8); null gives "(null)" len 6, else text=buffer, length halved and flag +0x4c=1 when wide per 0x145333f90. Called from the format dispatcher 0x1453331a8 (call site 0x145333251); not a general null-string emitter.'),
'0x145333750':(R,None,'String arg handler for sprintf-style dispatcher 0x1453331a8: pops pointer vararg, precision -1 -> INT_MAX, narrow case substitutes "(null)" and counts MBCS chars with Ne_Crt_Mbs_CountChars, wide case substitutes L"(null)", sets +0x4c=1 and uses 0x14535e690; stores length at +0x48.'),
'0x1453337ec':(R,None,'Counts characters in the byte string at ctx+0x40 up to param_2 using the locale ctype table (+0x18) with the lead-byte bit (sign of the table short) to skip trail bytes; stops at NUL; returns the count; calls Ne_Crt_LocaleUpdate_Init first.'),
'0x145333860':(R,None,fl),
'0x145333ac8':(N,'Ne_Crt_Printf_StoreCharCountArg_145333ac8',sc),
'0x145333fd0':(R,None,iw+' Digit emitters 0x14533875c / 0x1453387fc; caller 0x1453332e8.'),
'0x1453341dc':(R,None,iw+' Digit emitters 0x14533889c / 0x145338924; caller 0x1453332ad.'),
'0x145334c00':(R,None,ia+' Digit emitters 0x145338e70 / 0x145338ef4 (hex path, param_2 selects case).'),
'0x145334e04':(R,None,ia+' Digit emitters 0x145338f78 / 0x145338fe8 (octal path, also reached with # flag 0x80).'),
'0x145335008':(R,None,ia+' Digit emitters FUN_145339058 / FUN_145339108; used for d/i/u; includes the zero-value flag clear.'),
'0x14533520c':(R,None,iw+' Digit emitters 0x1453391b4 / 0x145339254; caller wide state machine 0x14533015c (x/X/p).'),
'0x145335418':(R,None,iw+' Digit emitters 0x1453392f4 / 0x14533937c; caller wide state machine 0x14533015c (octal).'),
'0x145335624':(R,None,iw+' Digit emitters Ne_Crt_Printf_UIntToWideDigits64 / UIntToWideDigits32; caller 0x14533015c (d/i/u).'),
'0x145335830':(R,None,ia+' Digit emitters 0x145339584 / 0x145339608; caller 0x14532f120 (x/X/p).'),
}
build('b018',d)
