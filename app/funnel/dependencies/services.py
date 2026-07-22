from typing import Annotated

from fastapi import Depends

from app.funnel.dependencies.repositories import FunnelRepositoryDep
from app.funnel.services.delivery import DeliveryService
from app.funnel.services.registration import RegistrationService


def get_registration_service(repository: FunnelRepositoryDep) -> RegistrationService:
    return RegistrationService(repository)


def get_delivery_service(repository: FunnelRepositoryDep) -> DeliveryService:
    return DeliveryService(repository)


RegistrationServiceDep = Annotated[RegistrationService, Depends(get_registration_service)]
DeliveryServiceDep = Annotated[DeliveryService, Depends(get_delivery_service)]
