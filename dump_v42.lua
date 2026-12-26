local objects, subs = {}, {}
local lvgl = {}
lvgl.FLAG = {SCROLLABLE=1, CLICKABLE=2, EVENT_BUBBLE=3, HIDDEN=4}
lvgl.ALIGN = {CENTER=1}
lvgl.OPA = function(x) return x end
lvgl.HOR_RES = function() return 480 end
lvgl.VER_RES = function() return 480 end
local function newobj(self, props)
  local o = {props=props or {}, hidden=false}
  function o:clear_flag(f) if f==4 then self.hidden=false end end
  function o:add_flag(f) if f==4 then self.hidden=true end end
  function o:set(t) for k,v in pairs(t) do self.props[k]=v end end
  function o:Image(t) local x=newobj(self,t); x.kind='image'; objects[#objects+1]=x; return x end
  return o
end
local OBJ = {}
setmetatable(OBJ, {__call=function(_,self,props) return newobj(self,props) end})
OBJ.Image = function(self,props) local x=newobj(self,props); x.kind='image'; objects[#objects+1]=x; return x end
lvgl.Object = OBJ
lvgl.Timer = setmetatable({}, {__call=function(_,props)
  local t=props; t.resume=function() end; t.pause=function() end; return t
end})
package.preload['lvgl'] = function() return lvgl end
local dataman = {}
function dataman.subscribe(key, obj, fn) subs[#subs+1] = {key=key, fn=fn, obj=obj}; return #subs end
package.preload['dataman'] = function() return dataman end
SCRIPT_PATH = '/sdcard/test/'

-- fixed sample date/time (2026-12-26 19:38:42 SAT)
os.date = function(fmt)
  return {year=2026, month=12, day=26, hour=19, min=38, sec=42,
          wday=7, yday=360, isdst=false}
end

local BASE = (arg and arg[0] or ''):match('(.*/)') or './'
local mode = arg and arg[1] or 'normal'
local path = mode == 'aod'
  and BASE .. 'face_v42/aod_overlay.lua'
  or BASE .. 'face_v42/daymatter.lua'
assert(loadfile(path))()

local function feed(key, value)
  for _, s in ipairs(subs) do
    if s.key == key then s.fn(nil, value) end
  end
end
local vals = {
  weatherCurrentWeather = 2 * 256,
  weatherCurrentTemperature = 28 * 256,
  weatherCurrentWindLevel = 3 * 256,
  weatherCurrentWindDirection = 225 * 256,
  weatherTodayTemperatureMin = 21 * 256,
  weatherTodayTemperatureMax = 31 * 256,
  weatherCurrentUVIndex = 2 * 256,
  weatherCurrentAirQualityIndex = 42 * 256,
  weatherCurrentSunRiseHour = 7 * 256,
  weatherCurrentSunRiseMinute = 12 * 256,
  weatherCurrentSunSetHour = 16 * 256,
  weatherCurrentSunSetMinute = 58 * 256,
  systemStatusBattery = 60 * 256,
  healthStepCount = 2560 * 256,
  healthSleepDuration = 1843,
  healthHeartRate = 78 * 256,
  systemSensorFusionAltitude = 55 * 256,
  healthCalorieValue = 842 * 256,
}
for key, value in pairs(vals) do feed(key, value) end

for i, o in ipairs(objects) do
  if (not o.hidden) and o.props.src and o.props.x and o.props.y then
    local name = string.match(o.props.src, '([^/]+)$')
    print(string.format('%d %d %d %s', i, math.floor(o.props.x + 0.5), math.floor(o.props.y + 0.5), name))
  end
end
