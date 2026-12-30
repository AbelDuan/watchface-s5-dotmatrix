-- Garmin-style S5 watchface v48 preview · 顶部天气按实际可见墨迹居中
local lvgl = require("lvgl")
local dataman = require("dataman")
local function img(name) return SCRIPT_PATH .. name end
local AOD = false
local PAD = 1.0
local function R(x) return math.floor(x + 0.5) end

local TH_GL = {["0"]={29.875,"th0.png"};["1"]={22.488,"th1.png"};["2"]={27.758,"th2.png"};["3"]={27.988,"th3.png"};["4"]={28.820,"th4.png"};["5"]={28.180,"th5.png"};["6"]={29.189,"th6.png"};["7"]={25.814,"th7.png"};["8"]={30.080,"th8.png"};["9"]={29.254,"th9.png"};["-"]={21.574,"thm.png"}}
local W_GL = {["0"]={13.158,"w0.png"};["1"]={9.209,"w1.png"};["2"]={12.010,"w2.png"};["3"]={12.309,"w3.png"};["4"]={12.500,"w4.png"};["5"]={12.355,"w5.png"};["6"]={12.570,"w6.png"};["7"]={11.174,"w7.png"};["8"]={13.170,"w8.png"};["9"]={12.689,"w9.png"};["-"]={9.467,"wm.png"};["S"]={12.598,"wS.png"};["W"]={21.217,"wW.png"};["N"]={15.244,"wN.png"};["E"]={12.311,"wE.png"};[" "]={5.900,""}}
local V_GL = {["0"]={12.172,"v0.png"};["1"]={8.518,"v1.png"};["2"]={11.107,"v2.png"};["3"]={11.385,"v3.png"};["4"]={11.562,"v4.png"};["5"]={11.428,"v5.png"};["6"]={11.627,"v6.png"};["7"]={10.336,"v7.png"};["8"]={12.182,"v8.png"};["9"]={11.738,"v9.png"};["-"]={8.756,"vm.png"};[":"]={5.059,"vc.png"};["S"]={11.652,"vS.png"};["W"]={19.625,"vW.png"};["N"]={14.100,"vN.png"};["E"]={11.387,"vE.png"};[" "]={5.457,""}}
local D_GL = {["0"]={13.580,"d0.png"};["1"]={10.223,"d1.png"};["2"]={12.617,"d2.png"};["3"]={12.723,"d3.png"};["4"]={13.100,"d4.png"};["5"]={12.809,"d5.png"};["6"]={13.268,"d6.png"};["7"]={11.734,"d7.png"};["8"]={13.672,"d8.png"};["9"]={13.297,"d9.png"};["/"]={9.346,"ds.png"}}
local C_GL = {["0"]={14.809,"c0.png"};["1"]={9.812,"c1.png"};["2"]={13.344,"c2.png"};["3"]={13.838,"c3.png"};["4"]={13.914,"c4.png"};["5"]={13.859,"c5.png"};["6"]={13.922,"c6.png"};["7"]={12.422,"c7.png"};["8"]={14.760,"c8.png"};["9"]={14.127,"c9.png"};["."]={5.891,"cd.png"};["-"]={10.625,"cm.png"}}
local TU_W = 36.068
local VU_W = 14.699
local WIND_PNG_Y = 136
local LUNAR = {{739143,10,0},{739173,11,0},{739202,12,0},{739232,1,0},{739261,2,0},{739291,3,0},{739320,4,0},{739349,5,0},{739379,6,0},{739408,7,0},{739438,8,0},{739468,9,0},{739497,10,0},{739527,11,0},{739557,12,0},{739586,1,0},{739616,2,0},{739645,3,0},{739675,4,0},{739704,5,0},{739733,6,0},{739763,6,1},{739792,7,0},{739822,8,0},{739851,9,0},{739881,10,0},{739911,11,0},{739941,12,0},{739970,1,0},{740000,2,0},{740029,3,0},{740059,4,0},{740088,5,0},{740117,6,0},{740147,7,0},{740176,8,0},{740205,9,0},{740235,10,0},{740265,11,0},{740295,12,0},{740324,1,0},{740354,2,0},{740384,3,0},{740413,4,0},{740443,5,0},{740472,6,0},{740501,7,0},{740531,8,0},{740560,9,0},{740589,10,0},{740619,11,0},{740649,12,0},{740678,1,0},{740708,2,0},{740738,3,0},{740768,4,0},{740797,5,0},{740827,5,1},{740856,6,0},{740885,7,0},{740915,8,0},{740944,9,0},{740973,10,0},{741003,11,0},{741033,12,0},{741062,1,0},{741092,2,0},{741122,3,0},{741151,4,0},{741181,5,0},{741210,6,0},{741240,7,0},{741269,8,0},{741299,9,0},{741328,10,0},{741357,11,0},{741387,12,0},{741417,1,0},{741446,2,0},{741476,3,0},{741505,4,0},{741535,5,0},{741565,6,0},{741594,7,0},{741624,8,0},{741653,9,0},{741683,10,0},{741712,11,0},{741742,12,0},{741771,1,0},{741800,2,0},{741830,3,0},{741860,3,1},{741889,4,0},{741919,5,0},{741948,6,0},{741978,7,0},{742008,8,0},{742037,9,0},{742067,10,0},{742096,11,0},{742126,12,0},{742155,1,0},{742185,2,0},{742214,3,0},{742243,4,0},{742273,5,0},{742302,6,0},{742332,7,0},{742362,8,0},{742391,9,0},{742421,10,0},{742451,11,0},{742480,12,0},{742510,1,0},{742539,2,0},{742569,3,0},{742598,4,0},{742627,5,0},{742657,6,0},{742686,7,0},{742716,8,0},{742745,9,0},{742775,10,0},{742805,11,0},{742835,11,1},{742864,12,0},{742894,1,0},{742923,2,0},{742953,3,0},{742982,4,0},{743011,5,0},{743041,6,0},{743070,7,0},{743100,8,0},{743129,9,0},{743159,10,0},{743189,11,0},{743218,12,0},{743248,1,0},{743278,2,0},{743307,3,0},{743337,4,0},{743366,5,0},{743395,6,0},{743425,7,0},{743454,8,0},{743483,9,0},{743513,10,0},{743543,11,0},{743572,12,0},{743602,1,0},{743632,2,0},{743662,3,0},{743691,4,0},{743721,5,0},{743750,6,0},{743779,6,1},{743809,7,0},{743838,8,0},{743867,9,0},{743897,10,0},{743926,11,0}}
local LMON = {{41.200,"lm_0.png"},{41.200,"lm_1.png"},{41.200,"lm_2.png"},{41.200,"lm_3.png"},{41.200,"lm_4.png"},{41.200,"lm_5.png"},{41.200,"lm_6.png"},{41.200,"lm_7.png"},{41.200,"lm_8.png"},{41.200,"lm_9.png"},{41.200,"lm_10.png"},{41.200,"lm_11.png"}}
local LLEAP = {{41.200,"ll_0.png"},{41.200,"ll_1.png"},{41.200,"ll_2.png"},{41.200,"ll_3.png"},{41.200,"ll_4.png"},{41.200,"ll_5.png"},{41.200,"ll_6.png"},{41.200,"ll_7.png"},{41.200,"ll_8.png"},{41.200,"ll_9.png"},{41.200,"ll_10.png"},{41.200,"ll_11.png"}}
local LDAY = {{41.200,"ld_0.png"},{41.200,"ld_1.png"},{41.200,"ld_2.png"},{41.200,"ld_3.png"},{41.200,"ld_4.png"},{41.200,"ld_5.png"},{41.200,"ld_6.png"},{41.200,"ld_7.png"},{41.200,"ld_8.png"},{41.200,"ld_9.png"},{41.200,"ld_10.png"},{41.200,"ld_11.png"},{41.200,"ld_12.png"},{41.200,"ld_13.png"},{41.200,"ld_14.png"},{41.200,"ld_15.png"},{41.200,"ld_16.png"},{41.200,"ld_17.png"},{41.200,"ld_18.png"},{41.200,"ld_19.png"},{41.200,"ld_20.png"},{41.200,"ld_21.png"},{41.200,"ld_22.png"},{41.200,"ld_23.png"},{41.200,"ld_24.png"},{41.200,"ld_25.png"},{41.200,"ld_26.png"},{41.200,"ld_27.png"},{41.200,"ld_28.png"},{41.200,"ld_29.png"}}

-- 顶部天气：云、当前温度、右侧 L/H、下方风速，整组水平居中
local TOP_LABEL_X = 86.0
local TOP_CLOUD_W = 56.0
local TOP_ICON_HALF = 32.0
local TOP_ICON_Y = 86
local TOP_TEMP_Y = 82
local WIND_TEXT_DX = 22.0
local WIND_TEXT_Y = 127
local WIND_ICON_Y = WIND_PNG_Y
local TOP_LH_GAP = 12.0
local TOP_LH_ICON = 17.5
local TOP_LH_INNER = 5.0
local TOP_LH_ROW1_CY = 107.25
local TOP_LH_ROW2_CY = 128.75
local TOP_LH_IMG_Y1 = 93
local TOP_LH_IMG_Y2 = 115
local TOP_LH_ICON_Y1 = 95
local TOP_LH_ICON_Y2 = 117
-- 64×64 天气图标 alpha 可见边界；居中时按真实墨迹，而不是图标框。
local WX_INK_L = { cloudy = 1, sunny = 7, partly = 3, rain = 7, snow = 7 }
local WX_INK_R = { cloudy = 63, sunny = 57, partly = 64, rain = 57, snow = 57 }

-- 时间：固定 71 宽格，整组与右侧块一起居中
local TCELL = 71.0
local TIME_Y = 182
local TIME_LEFT = {42.2, 113.2, 207.2, 278.2}
local COLON_X = 190.7
local COLON_Y = 198
local BLOCK_LEFT = 354.2
local WEEKDAY_Y = 188
local DATE_Y = 211
local LUNAR_Y = 236
local DATE_TRACK = 1.2
local LUNAR_GAP = 1.2

-- 天气详情只剩一排日出日落
local WX_Y = 310.0
local WX_TY = 289
local WX_ICON, WX_GAP, WX_TILE = 17.5, 5.0, 12.0
local WX_PAIR_GAP = 28.0
-- 四个分组按“图标+数值”整体宽度居中；UV/空气分组中心从 82/398 收至 90/390。
local UV_CX, AQI_CX = 90.0, 390.0

-- 底栏：睡眠/心率圆 + 中心三项统计
local STAT_ICON, STAT_GAP, STAT_TILE = 17.5, 5.0, 12.0
local STAT_ROW = {366.0, 393.0, 421.0}
local STAT_IMG_Y = {345, 372, 400}
local STAT_ICON_CY = {359.4, 386.4, 414.4}
local CIRCLE_R, CIRCLE_CY = 35.0, 368.0
local CIRCLE_LX, CIRCLE_RX = 136.0, 344.0
local CIRCLE_VALUE_Y = 347
local CIRCLE_ICON_Y = 373

local root = lvgl.Object(nil, {
    w = lvgl.HOR_RES(), h = lvgl.VER_RES(),
    bg_color = 0, bg_opa = lvgl.OPA(100), border_width = 0, pad_all = 0,
})
root:clear_flag(lvgl.FLAG.SCROLLABLE)
root:add_flag(lvgl.FLAG.CLICKABLE)
root:add_flag(lvgl.FLAG.EVENT_BUBBLE)
local face = lvgl.Object(root, {
    w = 480, h = 480, align = lvgl.ALIGN.CENTER,
    bg_opa = 0, border_width = 0, pad_all = 0,
})
face:clear_flag(lvgl.FLAG.SCROLLABLE)
face:add_flag(lvgl.FLAG.EVENT_BUBBLE)
local function mk(name, x, y)
    local o = face:Image { src = img(name), x = x, y = y }
    o:clear_flag(lvgl.FLAG.SCROLLABLE)
    o:add_flag(lvgl.FLAG.EVENT_BUBBLE)
    return o
end
local function setSrc(o, name) o:set { src = img(name) } end
local function show(o, v)
    if v then o:clear_flag(lvgl.FLAG.HIDDEN) else o:add_flag(lvgl.FLAG.HIDDEN) end
end
local function newPool(n, src)
    local t = {}
    for i = 1, n do t[i] = mk(src, 0, 0) end
    return t
end

if not AOD then bg = mk("bg.png", 0, 0) end

local weatherIcon = mk("wx_cloudy.png", 0, TOP_ICON_Y)
local topTempObjs = newPool(5, "th0.png")
local windIcon = mk("wind.png", 0, WIND_ICON_Y)
local windObjs = newPool(5, "w0.png")
local iconLowTop = mk("ic_low.png", 0, 0)
local iconHighTop = mk("ic_high.png", 0, 0)
local topLowObjs = newPool(5, "v0.png")
local topHighObjs = newPool(5, "v0.png")

local colonObj = mk("colon.png", R(COLON_X), COLON_Y)
local timeObjs = nil
if not AOD then
    timeObjs = newPool(4, "tma0.png")
    for i = 1, 4 do timeObjs[i]:set { x = R(TIME_LEFT[i]), y = TIME_Y } end
end
local secObj = nil
if not AOD then secObj = mk("sec00.png", 0, 0) end
local wdObjs = {}
for i = 1, 7 do wdObjs[i] = mk("weekday_" .. i .. ".png", R(BLOCK_LEFT), WEEKDAY_Y) end
local dateObjs = newPool(5, "d0.png")
for i = 1, 5 do dateObjs[i]:set { y = DATE_Y } end
local lunarMonthObj = mk("lm_0.png", R(BLOCK_LEFT), LUNAR_Y)
local lunarDayObj = mk("ld_0.png", R(BLOCK_LEFT), LUNAR_Y)

local iconRise = mk("ic_rise.png", 0, 0)
local iconSet = mk("ic_set.png", 0, 0)
local riseObjs = newPool(5, "v0.png")
local setObjs = newPool(5, "v0.png")
local iconUv = mk("ic_sun.png", 0, 0)
local iconAqi = mk("ic_leaf.png", 0, 0)
local uvObjs = newPool(2, "v0.png")
local aqiObjs = newPool(3, "v0.png")

local iconAlt = mk("ic_alt.png", 0, 0)
local iconFlame = mk("ic_flame.png", 0, 0)
local iconSteps = mk("ic_steps_small.png", 0, 0)
local altObjs = newPool(6, "v0.png")
local kcalObjs = newPool(6, "v0.png")
local stepObjs = newPool(7, "v0.png")

local circleMoon = mk("circle_moon.png", R(CIRCLE_LX - 12), CIRCLE_ICON_Y)
local circleHeart = mk("circle_heart.png", R(CIRCLE_RX - 12), CIRCLE_ICON_Y)
local sleepValObjs = newPool(5, "c0.png")
local heartValObjs = newPool(4, "c0.png")

local battObjs = {}
for i = 1, 5 do
    battObjs[i] = mk("bar_empty.png", R(216.6 + (i - 1) * 10.2), 50)
end

-- ---------- text helpers ----------
local function sWidth(s, gl, track)
    local w = 0
    for i = 1, #s do
        local g = gl[string.sub(s, i, i)]
        if g then w = w + g[1] end
    end
    if track and #s > 1 then w = w + track * (#s - 1) end
    return w
end

local function placeString(objs, s, gl, track, pen, y)
    track = track or 0
    for i = 1, #s do
        local g = gl[string.sub(s, i, i)]
        local o = objs[i]
        if g and g[2] ~= "" then
            show(o, true)
            setSrc(o, g[2])
            o:set { x = R(pen) - PAD, y = y }
        else
            show(o, false)
        end
        if g then pen = pen + g[1] + track else pen = pen + 5.0 + track end
    end
    for i = #s + 1, #objs do show(objs[i], false) end
    return pen
end

local function placeItemIcon(icon, left, rowY)
    icon:set {
        x = R(left + WX_ICON / 2 - WX_TILE),
        y = R(rowY - 5.8 - WX_TILE),
    }
end

-- ---------- data decode ----------
local function encInt(v)
    if v == nil or v == 2147483647 or v == 4294967295 then return nil end
    return math.floor(v / 256)
end
local function encTemp(v)
    if v == nil or v == 2147483647 or v == 4294967295 then return nil end
    if v > 32767 then v = v - 65536 end
    return v / 256.0
end

local weatherCode, tempValue, windLevel, windDeg = nil, nil, nil, nil
local tmin, tmax = nil, nil
local uvVal, aqiVal = nil, nil
local sunRiseH, sunRiseM, sunSetH, sunSetM = nil, nil, nil, nil
local altValue, kcalValue, stepCount = nil, nil, nil
local sleepHours, heartBpm = nil, nil

local RAIN = {[3]=true,[7]=true,[8]=true,[9]=true,[10]=true,[11]=true,[12]=true,[19]=true,[21]=true,[22]=true,[23]=true,[24]=true,[25]=true,[301]=true}
local SNOW = {[6]=true,[13]=true,[14]=true,[15]=true,[16]=true,[17]=true,[26]=true,[27]=true,[28]=true,[302]=true}
local function weatherState(code)
    if code == nil then return "cloudy" end
    if code == 0 then return "sunny" end
    if code == 1 then return "partly" end
    if code == 2 then return "cloudy" end
    if SNOW[code] then return "snow" end
    if RAIN[code] then return "rain" end
    return "cloudy"
end
local function updateTopWeather()
    setSrc(weatherIcon, "wx_" .. weatherState(weatherCode) .. ".png")
end

local function tempStr(v)
    if v == nil then return "--" end
    local n = v >= 0 and math.floor(v + 0.5) or -math.floor(-v + 0.5)
    return string.format("%d", n)
end

local DIRS = { "N", "NE", "E", "SE", "S", "SW", "W", "NW" }
local function windStr()
    local s = "--"
    if windLevel ~= nil then
        s = string.format("%d", windLevel)
        if windDeg ~= nil then
            local idx = math.floor((((windDeg + 22.5) % 360) / 45) % 8)
            s = s .. " " .. DIRS[idx + 1]
        end
    end
    return s
end

local function drawTopLH(icon, objs, s, left, imgY, iconY)
    icon:set { x = R(left + TOP_LH_ICON / 2 - WX_TILE), y = iconY }
    local pen = left + TOP_LH_ICON + TOP_LH_INNER
    local n = #s
    for i = 1, n do
        local g = V_GL[string.sub(s, i, i)]
        local o = objs[i]
        if g then
            show(o, true)
            setSrc(o, g[2])
            o:set { x = R(pen) - PAD, y = imgY }
        end
        pen = pen + (g and g[1] or 5.0)
    end
    local o = objs[n + 1]
    show(o, true)
    setSrc(o, "vu.png")
    o:set { x = R(pen) - PAD, y = imgY }
    for i = n + 2, #objs do show(objs[i], false) end
end

local function layoutTop()
    local ts = tempStr(tempValue)
    local ws = windStr()
    local sLow = tempStr(tmin)
    local sHigh = tempStr(tmax)
    local tempW = sWidth(ts, TH_GL, 0) + TU_W
    local windW = WIND_TEXT_DX + sWidth(ws, W_GL, 0.2)
    local lowW = TOP_LH_ICON + TOP_LH_INNER + sWidth(sLow, V_GL, 0) + VU_W
    local highW = TOP_LH_ICON + TOP_LH_INNER + sWidth(sHigh, V_GL, 0) + VU_W
    local lhW = math.max(lowW, highW)
    local contentW = math.max(tempW + TOP_LH_GAP + lhW, windW)
    local left = 240 - (TOP_LABEL_X + contentW) / 2

    -- 以天气图标、当前温度、L/H 两行和风速的真实可见边界求中。
    local state = weatherState(weatherCode)
    local wxL = WX_INK_L[state] or 1
    local wxR = WX_INK_R[state] or 63
    local tempEnd = left + TOP_LABEL_X + sWidth(ts, TH_GL, 0)
    local lhLeft0 = left + TOP_LABEL_X + tempW + TOP_LH_GAP
    local lowEnd = lhLeft0 + TOP_LH_ICON + TOP_LH_INNER + sWidth(sLow, V_GL, 0)
    local highEnd = lhLeft0 + TOP_LH_ICON + TOP_LH_INNER + sWidth(sHigh, V_GL, 0)
    local inkL = math.min(
        left - 4.0 + wxL,
        R(left + TOP_LABEL_X) - PAD,
        R(lhLeft0 - 3.25) + 3.0,
        left + TOP_LABEL_X)
    local inkR = math.max(
        left - 4.0 + wxR,
        R(tempEnd) - PAD + 38.0,
        R(lowEnd) - PAD + 17.0,
        R(highEnd) - PAD + 17.0,
        left + TOP_LABEL_X + windW)
    left = left + (240.0 - (inkL + inkR) / 2.0)

    weatherIcon:set {
        x = R(left + TOP_CLOUD_W / 2 - TOP_ICON_HALF),
        y = TOP_ICON_Y,
    }
    local pen = left + TOP_LABEL_X
    local n = #ts
    for i = 1, n do
        local g = TH_GL[string.sub(ts, i, i)]
        local o = topTempObjs[i]
        if g then
            show(o, true)
            setSrc(o, g[2])
            o:set { x = R(pen) - PAD, y = TOP_TEMP_Y }
        end
        pen = pen + (g and g[1] or 5.0)
    end
    local o = topTempObjs[n + 1]
    show(o, true)
    setSrc(o, "tu.png")
    o:set { x = R(pen) - PAD, y = TOP_TEMP_Y }
    for i = n + 2, #topTempObjs do show(topTempObjs[i], false) end
    windIcon:set { x = R(left + TOP_LABEL_X), y = WIND_ICON_Y }
    placeString(windObjs, ws, W_GL, 0.2, left + TOP_LABEL_X + WIND_TEXT_DX, WIND_TEXT_Y)

    local lhLeft = left + TOP_LABEL_X + tempW + TOP_LH_GAP
    drawTopLH(iconLowTop, topLowObjs, sLow, lhLeft, TOP_LH_IMG_Y1, TOP_LH_ICON_Y1)
    drawTopLH(iconHighTop, topHighObjs, sHigh, lhLeft, TOP_LH_IMG_Y2, TOP_LH_ICON_Y2)
end

local function sunStr(h, m)
    if h == nil or m == nil then return "--:--" end
    return string.format("%02d:%02d", h, m)
end

local function updateSun()
    local s1 = sunStr(sunRiseH, sunRiseM)
    local s2 = sunStr(sunSetH, sunSetM)
    local w1 = WX_ICON + WX_GAP + sWidth(s1, V_GL, 0.2)
    local w2 = WX_ICON + WX_GAP + sWidth(s2, V_GL, 0.2)
    local x = 240 - (w1 + WX_PAIR_GAP + w2) / 2
    placeItemIcon(iconRise, x, WX_Y)
    placeString(riseObjs, s1, V_GL, 0.2, x + WX_ICON + WX_GAP, WX_TY)
    x = x + w1 + WX_PAIR_GAP
    placeItemIcon(iconSet, x, WX_Y)
    placeString(setObjs, s2, V_GL, 0.2, x + WX_ICON + WX_GAP, WX_TY)
end

local function drawRowText(objs, icon, s, centerX)
    local w = sWidth(s, V_GL, 0.2)
    local total = WX_ICON + WX_GAP + w
    local left = centerX - total / 2
    placeItemIcon(icon, left, WX_Y)
    placeString(objs, s, V_GL, 0.2, left + WX_ICON + WX_GAP, WX_TY)
end

local function updateUV()
    local s = "--"
    if uvVal ~= nil then
        s = string.format("%d", math.max(0, math.min(99, math.floor(uvVal + 0.5))))
    end
    drawRowText(uvObjs, iconUv, s, UV_CX)
end

local function updateAQI()
    local s = "--"
    if aqiVal ~= nil then
        s = string.format("%d", math.max(0, math.min(999, math.floor(aqiVal + 0.5))))
    end
    drawRowText(aqiObjs, iconAqi, s, AQI_CX)
end

local function setBattery(pct)
    local lit = 0
    if pct ~= nil then
        lit = math.floor(pct / 20 + 0.5)
        if lit < 0 then lit = 0 elseif lit > 5 then lit = 5 end
    end
    for i = 1, 5 do
        local src = "bar_empty.png"
        if i <= lit then
            src = (lit == 1) and "bar_red.png" or "bar_lit.png"
        end
        setSrc(battObjs[i], src)
    end
end

local function drawStat(objs, icon, s, base, imgY, iconCy)
    local w = sWidth(s, V_GL, 0.2)
    local total = STAT_ICON + STAT_GAP + w
    local left = 240 - total / 2
    icon:set {
        x = R(left + STAT_ICON / 2 - STAT_TILE),
        y = R(iconCy - STAT_TILE),
    }
    placeString(objs, s, V_GL, 0.2, left + STAT_ICON + STAT_GAP, imgY)
end

local function layoutStats()
    local sAlt = (altValue ~= nil) and string.format("%d", altValue) or "--"
    local sKcal = (kcalValue ~= nil) and string.format("%d", kcalValue) or "--"
    local sStep = (stepCount ~= nil) and string.format("%d", stepCount) or "--"
    drawStat(altObjs, iconAlt, sAlt, STAT_ROW[1], STAT_IMG_Y[1], STAT_ICON_CY[1])
    drawStat(kcalObjs, iconFlame, sKcal, STAT_ROW[2], STAT_IMG_Y[2], STAT_ICON_CY[2])
    drawStat(stepObjs, iconSteps, sStep, STAT_ROW[3], STAT_IMG_Y[3], STAT_ICON_CY[3])
end

local function sleepStr()
    if sleepHours == nil then return "--" end
    if sleepHours >= 9.95 then return string.format("%.0f", sleepHours) end
    return string.format("%.1f", sleepHours)
end

local function layoutSleepCircle()
    local s = sleepStr()
    local w = sWidth(s, C_GL, 0)
    placeString(sleepValObjs, s, C_GL, 0, CIRCLE_LX - w / 2, CIRCLE_VALUE_Y)
end

local function layoutHeartCircle()
    local s = (heartBpm ~= nil) and string.format("%d", heartBpm) or "--"
    local w = sWidth(s, C_GL, 0)
    placeString(heartValObjs, s, C_GL, 0, CIRCLE_RX - w / 2, CIRCLE_VALUE_Y)
end

-- ---------- lunar ----------
local function luaOrdinal(y, m, d)
    if m <= 2 then y = y - 1; m = m + 12 end
    return 365 * y + math.floor(y / 4) - math.floor(y / 100) + math.floor(y / 400)
        + math.floor((153 * (m - 3) + 2) / 5) + d
end
local function lunarFor(now)
    local today = luaOrdinal(now.year, now.month, now.day)
    for i = #LUNAR, 1, -1 do
        local e = LUNAR[i]
        if e[1] <= today then
            local m, leap = e[2], e[3]
            local day = today - e[1] + 1
            local monthEntry = (leap == 1) and LLEAP[m] or LMON[m]
            local dayEntry = LDAY[day]
            if monthEntry and dayEntry then return monthEntry, dayEntry end
            return nil, nil
        end
    end
    return nil, nil
end

-- ---------- date / time ----------
local function refreshDate()
    local now = os.date("*t")
    local ds = string.format("%d/%d", now.month, now.day)
    placeString(dateObjs, ds, D_GL, DATE_TRACK, BLOCK_LEFT, DATE_Y)
    for i = 1, 7 do
        show(wdObjs[i], i == now.wday)
        if i == now.wday then wdObjs[i]:set { x = R(BLOCK_LEFT), y = WEEKDAY_Y } end
    end
    local me, de = lunarFor(now)
    if me and de then
        local wm = me[1]
        show(lunarMonthObj, true)
        setSrc(lunarMonthObj, me[2])
        lunarMonthObj:set { x = R(BLOCK_LEFT) - PAD, y = LUNAR_Y }
        show(lunarDayObj, true)
        setSrc(lunarDayObj, de[2])
        lunarDayObj:set { x = R(BLOCK_LEFT + wm + LUNAR_GAP) - PAD, y = LUNAR_Y }
    else
        show(lunarMonthObj, false)
        show(lunarDayObj, false)
    end
end

local function refreshTime()
    if AOD then return end
    local now = os.date("*t")
    local s = string.format("%02d%02d", now.hour, now.min)
    for i = 1, 4 do
        setSrc(timeObjs[i], "tma" .. string.sub(s, i, i) .. ".png")
    end
    local si = now.sec
    setSrc(secObj, string.format("sec%02d.png", si))
    local ang = si * 6.0 * math.pi / 180.0
    local cx = 240 + 214.0 * math.sin(ang)
    local cy = 240 - 214.0 * math.cos(ang)
    secObj:set { x = R(cx - 32), y = R(cy - 32) }
end

-- ---------- subscriptions ----------
local function sub(key, owner, fn)
    local ok, err = pcall(function()
        dataman.subscribe(key, owner, function(_, value)
            local ok2, err2 = pcall(fn, value)
            if AOD then pcall(refreshDate) end
        end)
    end)
end

sub("weatherCurrentWeather", weatherIcon, function(v)
    weatherCode = encInt(v); updateTopWeather()
end)
sub("weatherCurrentTemperature", topTempObjs[1], function(v)
    tempValue = encTemp(v); layoutTop()
end)
sub("weatherCurrentWindLevel", windIcon, function(v)
    windLevel = encInt(v); layoutTop()
end)
sub("weatherCurrentWindDirection", windObjs[1], function(v)
    windDeg = encInt(v); layoutTop()
end)
sub("weatherTodayTemperatureMin", topLowObjs[1], function(v)
    tmin = encTemp(v); layoutTop()
end)
sub("weatherTodayTemperatureMax", topHighObjs[1], function(v)
    tmax = encTemp(v); layoutTop()
end)
sub("weatherCurrentUVIndex", uvObjs[1], function(v)
    uvVal = encInt(v); updateUV()
end)
sub("weatherCurrentAirQualityIndex", aqiObjs[1], function(v)
    aqiVal = encInt(v); updateAQI()
end)
sub("weatherCurrentSunRiseHour", riseObjs[1], function(v)
    sunRiseH = encInt(v); updateSun()
end)
sub("weatherCurrentSunRiseMinute", riseObjs[2], function(v)
    sunRiseM = encInt(v); updateSun()
end)
sub("weatherCurrentSunSetHour", setObjs[1], function(v)
    sunSetH = encInt(v); updateSun()
end)
sub("weatherCurrentSunSetMinute", setObjs[2], function(v)
    sunSetM = encInt(v); updateSun()
end)
sub("systemStatusBattery", battObjs[1] or root, function(v)
    setBattery(encInt(v))
end)
sub("systemSensorFusionAltitude", altObjs[1], function(v)
    altValue = encInt(v); layoutStats()
end)
sub("healthCalorieValue", kcalObjs[1], function(v)
    kcalValue = encInt(v); layoutStats()
end)
sub("healthStepCount", stepObjs[1], function(v)
    stepCount = encInt(v); layoutStats()
end)
sub("healthSleepDuration", sleepValObjs[1], function(v)
    if v == nil or v < 0 or v > 24 * 256 then
        sleepHours = nil
    else
        sleepHours = v / 256.0
    end
    layoutSleepCircle()
end)
sub("healthHeartRate", heartValObjs[1], function(v)
    if type(v) ~= "number" or v ~= v then return end
    local bpm = math.floor(v / 256)
    if v == 2147483647 or v == 4294967295 or bpm < 25 or bpm > 250 then return end
    heartBpm = bpm
    layoutHeartCircle()
end)

refreshDate()
if not AOD then refreshTime() end
updateTopWeather()
layoutTop()
updateSun()
updateUV()
updateAQI()
layoutStats()
layoutSleepCircle()
layoutHeartCircle()

local active = true
local timer = lvgl.Timer {
    period = AOD and 30000 or 500,
    repeat_count = -1,
    cb = function()
        if active then
            refreshTime()
            refreshDate()
        end
    end,
}
timer:resume()
function ScreenStateChangedCB(previous, current, reason)
    active = current == "ON" or current == "AOD"
    if active then
        refreshTime()
        refreshDate()
        timer:resume()
    else
        timer:pause()
    end
end
