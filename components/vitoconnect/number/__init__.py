import esphome.codegen as cg
import esphome.config_validation as cv
from esphome.components import number
from esphome.const import CONF_ADDRESS, CONF_NAME, CONF_UPDATE_INTERVAL, UNIT_CELSIUS, DEVICE_CLASS_TEMPERATURE
from .. import CONF_VITOCONNECT_ID, VitoConnect, vitoconnect_ns

DEPENDENCIES = ["vitoconnect"]
OPTOLINKNumber = vitoconnect_ns.class_("OPTOLINKNumber", number.Number)
CONFIG_SCHEMA = number.number_schema(OPTOLINKNumber, unit_of_measurement=UNIT_CELSIUS, device_class=DEVICE_CLASS_TEMPERATURE).extend({
    cv.GenerateID(CONF_VITOCONNECT_ID): cv.use_id(VitoConnect),
    cv.Required(CONF_ADDRESS): cv.All(cv.uint16_t, cv.one_of(0x2000, 0x2006, 0x2007, 0x2022, 0x6000, 0x600C)),
    cv.Optional(CONF_UPDATE_INTERVAL, default="60s"): cv.positive_time_period_milliseconds,
})

async def to_code(config):
    address = config[CONF_ADDRESS]
    if address == 0x2006:
        minimum, maximum, step = -15, 40, 1
    elif address == 0x2007:
        minimum, maximum, step = 0, 3.5, 0.1
    elif address in (0x6000, 0x600C):
        minimum, maximum, step = 10, 60, 1
    else:
        minimum, maximum, step = 10, 30, 1
    var = await number.new_number(config, min_value=minimum, max_value=maximum, step=step)
    hub = await cg.get_variable(config[CONF_VITOCONNECT_ID])
    cg.add(var.set_parent(hub))
    cg.add(var.setAddress(config[CONF_ADDRESS]))
    cg.add(var.setLength(2))
    cg.add(hub.register_datapoint(var, config[CONF_UPDATE_INTERVAL], config.get(CONF_NAME, "")))
