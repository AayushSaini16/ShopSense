from time import perf_counter
from typing import Literal

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Path,
    Query,
    status,
)

from app.services.lab_engine import (
    RecommendationLabEngine,
    get_lab_engine,
)


router = APIRouter(
    prefix="/lab",
    tags=["ML Recommendation Lab"],
)


def verify_profile(
    engine: RecommendationLabEngine,
    profile_id: int,
):

    if profile_id not in engine.profile_map:

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Customer profile not found",
        )


@router.get(
    "/statistics",
    summary="Get ML training dataset statistics",
)
def get_statistics(

    engine: RecommendationLabEngine = Depends(
        get_lab_engine
    ),

):

    return engine.statistics


@router.get(
    "/profiles",
    summary="Get historical demonstration profiles",
)
def get_profiles(

    engine: RecommendationLabEngine = Depends(
        get_lab_engine
    ),

):

    profiles = engine.get_profiles()

    return {
        "count": len(profiles),
        "profiles": profiles,
    }


@router.get(
    "/history/{profile_id}",
    summary="Get historical purchase information",
)
def get_history(

    profile_id: int = Path(
        ...,
        gt=0,
    ),

    engine: RecommendationLabEngine = Depends(
        get_lab_engine
    ),

):

    verify_profile(engine, profile_id)

    return engine.get_history(profile_id)


@router.get(
    "/recommend/{profile_id}",
    summary="Generate ML recommendations",
)
def generate_recommendations(

    profile_id: int = Path(
        ...,
        gt=0,
    ),

    algorithm: Literal[
        "popularity",
        "content",
        "collaborative",
        "hybrid",
    ] = "hybrid",

    k: int = Query(
        default=10,
        ge=1,
        le=20,
    ),

    engine: RecommendationLabEngine = Depends(
        get_lab_engine
    ),

):

    verify_profile(engine, profile_id)

    start_time = perf_counter()

    result = engine.recommend(
        profile_id=profile_id,
        algorithm=algorithm,
        k=k,
    )

    elapsed = (
        perf_counter() - start_time
    ) * 1000

    result["inference_time_ms"] = round(
        elapsed,
        3,
    )

    return result


@router.get(
    "/compare/{profile_id}",
    summary="Compare recommendation algorithms",
)
def compare_algorithms(

    profile_id: int = Path(
        ...,
        gt=0,
    ),

    k: int = Query(
        default=5,
        ge=1,
        le=10,
    ),

    engine: RecommendationLabEngine = Depends(
        get_lab_engine
    ),

):

    verify_profile(engine, profile_id)

    start_time = perf_counter()

    result = engine.compare(
        profile_id=profile_id,
        k=k,
    )

    elapsed = (
        perf_counter() - start_time
    ) * 1000

    result["inference_time_ms"] = round(
        elapsed,
        3,
    )

    return result


@router.get(
    "/evaluation",
    summary="Get offline recommendation evaluation metrics",
)
def get_evaluation(

    engine: RecommendationLabEngine = Depends(
        get_lab_engine
    ),

):

    return {
        "dataset": "UCI Online Retail",
        "evaluation_type": "Chronological holdout",
        "k": 10,
        "models": engine.evaluation,
    }