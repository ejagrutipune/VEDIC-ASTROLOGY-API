from fastapi import APIRouter

from app.api.v1.routes.ashtakavarga import router as ashtakavarga_router
from app.api.v1.routes.charts import router as charts_router
from app.api.v1.routes.clients import router as clients_router
from app.api.v1.routes.classifications import router as classifications_router
from app.api.v1.routes.compatibility import router as compatibility_router
from app.api.v1.routes.conditions import router as conditions_router
from app.api.v1.routes.dashas import router as dashas_router
from app.api.v1.routes.divisional_charts import router as divisional_charts_router
from app.api.v1.routes.houses import router as houses_router
from app.api.v1.routes.kundalis import router as kundalis_router
from app.api.v1.routes.locations import router as locations_router
from app.api.v1.routes.panchanga import router as panchanga_router
from app.api.v1.routes.relationships import router as relationships_router
from app.api.v1.routes.special_lagnas import router as special_lagnas_router
from app.api.v1.routes.strengths import router as strengths_router
from app.api.v1.routes.states import router as states_router
from app.api.v1.routes.summaries import router as summaries_router
from app.api.v1.routes.transits import router as transits_router
from app.api.v1.routes.upagrahas import router as upagrahas_router
from app.api.v1.routes.yogas import router as yogas_router

router = APIRouter()
router.include_router(ashtakavarga_router, prefix="/ashtakavarga", tags=["ashtakavarga"])
router.include_router(charts_router, prefix="/charts", tags=["charts"])
router.include_router(clients_router, prefix="/clients", tags=["clients"])
router.include_router(classifications_router, prefix="/classifications", tags=["classifications"])
router.include_router(compatibility_router, prefix="/compatibility", tags=["compatibility"])
router.include_router(conditions_router, prefix="/conditions", tags=["conditions"])
router.include_router(dashas_router, prefix="/dashas", tags=["dashas"])
router.include_router(
    divisional_charts_router,
    prefix="/divisional-charts",
    tags=["divisional charts"],
)
router.include_router(houses_router, prefix="/houses", tags=["houses"])
router.include_router(kundalis_router, prefix="/kundalis", tags=["kundalis"])
router.include_router(locations_router, prefix="/locations", tags=["locations"])
router.include_router(panchanga_router, prefix="/panchanga", tags=["panchanga"])
router.include_router(relationships_router, prefix="/relationships", tags=["relationships"])
router.include_router(special_lagnas_router, prefix="/special-lagnas", tags=["special lagnas"])
router.include_router(strengths_router, prefix="/strengths", tags=["strengths"])
router.include_router(states_router, prefix="/states", tags=["states"])
router.include_router(summaries_router, prefix="/summaries", tags=["summaries"])
router.include_router(transits_router, prefix="/transits", tags=["transits"])
router.include_router(upagrahas_router, prefix="/upagrahas", tags=["upagrahas"])
router.include_router(yogas_router, prefix="/yogas", tags=["yogas"])
