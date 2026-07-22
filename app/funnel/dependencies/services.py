from typing import Annotated

from fastapi import Depends

from app.funnel.dependencies.repositories import FunnelRepositoryDep
from app.funnel.services.funnel import DashboardService, DeliveryService, RegistrationService


def get_registration_service(repository: FunnelRepositoryDep) -> RegistrationService:
    return RegistrationService(repository)


def get_delivery_service(repository: FunnelRepositoryDep) -> DeliveryService:
    return DeliveryService(repository)


def get_dashboard_service(repository: FunnelRepositoryDep) -> DashboardService:
    return DashboardService(repository)


RegistrationServiceDep = Annotated[RegistrationService, Depends(get_registration_service)]
DeliveryServiceDep = Annotated[DeliveryService, Depends(get_delivery_service)]
DashboardServiceDep = Annotated[DashboardService, Depends(get_dashboard_service)]
