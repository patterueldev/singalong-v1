package io.patterueldev.admin

import io.patterueldev.auth.AuthRepository
import io.patterueldev.authuser.AuthUserRepository
import io.patterueldev.room.RoomRepository
import io.patterueldev.seeder.SeedersProperties
import org.springframework.beans.factory.annotation.Autowired
import org.springframework.context.annotation.Bean
import org.springframework.context.annotation.Configuration

@Configuration
open class AdminConfiguration {
    @Bean
    open fun adminService(
        @Autowired roomRepository: RoomRepository,
        @Autowired authRepository: AuthRepository,
        @Autowired authUserRepository: AuthUserRepository,
        @Autowired seedersProperties: SeedersProperties,
        @Autowired(required = false) coordinator: AdminCoordinator? = null,
    ) = AdminService(roomRepository, authRepository, authUserRepository, seedersProperties.room.id, coordinator)
}
