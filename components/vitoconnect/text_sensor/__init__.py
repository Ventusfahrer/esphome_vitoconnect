import esphome.codegen as cg
import esphome.config_validation as cv
from esphome.components import text_sensor
from esphome.const import CONF_ADDRESS, CONF_NAME, CONF_UPDATE_INTERVAL
from .. import CONF_VITOCONNECT_ID, VitoConnect, vitoconnect_ns

DEPENDENCIES = ["vitoconnect"]
HeatingScheduleText = vitoconnect_ns.class_("HeatingScheduleText", text_sensor.TextSensor)

CONFIG_SCHEMA = text_sensor.text_sensor_schema(HeatingScheduleText).extend({
    cv.GenerateID(CONF_VITOCONNECT_ID): cv.use_id(VitoConnect),
    cv.Required(CONF_ADDRESS): cv.All(
        cv.uint16_t, cv.one_of(0x9200, 0x9208, 0x9210, 0x9218, 0x9220, 0x9228, 0x9230,
                               0x92E0, 0x92E8, 0x92F0, 0x92F8, 0x9300, 0x9308, 0x9310)
    ),
    cv.Optional(CONF_UPDATE_INTERVAL, default="30min"): cv.positive_time_period_milliseconds,
})


async def to_code(config):
    var = await text_sensor.new_text_sensor(config)
    cg.add(var.set_base_address(config[CONF_ADDRESS]))
    cg.add(var.set_warm_water(config[CONF_ADDRESS] >= 0x92E0))
    hub = await cg.get_variable(config[CONF_VITOCONNECT_ID])
    for index in range(8):
        name = f"{config.get(CONF_NAME, 'HK1')} {index + 1}"
        cg.add(hub.register_datapoint(var.get_slot(index), config[CONF_UPDATE_INTERVAL], name))
