package io.patterueldev.seeder

import io.patterueldev.mongods.room.RoomDocument
import io.patterueldev.mongods.room.RoomDocumentRepository
import io.patterueldev.mongods.user.UserDocument
import io.patterueldev.mongods.user.UserDocumentRepository
import io.patterueldev.role.Role
import org.springframework.boot.CommandLineRunner
import org.springframework.context.annotation.Profile
import org.springframework.security.crypto.password.PasswordEncoder
import org.springframework.stereotype.Component

@Component
@Profile("!test")
class DataSeeder(
    private val userDocumentRepository: UserDocumentRepository,
    private val roomDocumentRepository: RoomDocumentRepository,
    private val passwordEncoder: PasswordEncoder,
    private val seedersProperties: SeedersProperties,
) : CommandLineRunner {
    override fun run(vararg args: String?) {
        val adminRoom = roomDocumentRepository.findRoomById(seedersProperties.room.id)

        if (adminRoom == null) {
            val newAdminRoom =
                RoomDocument(
                    id = seedersProperties.room.id,
                    name = seedersProperties.room.name,
                    passcode = passwordEncoder.encode(seedersProperties.room.passcode),
                    archivedAt = null,
                )
            roomDocumentRepository.save(newAdminRoom)
            println("Admin room created")
        } else {
            println("Admin room already exists")
        }

        // create admin user
        val admin = userDocumentRepository.findByUsername(seedersProperties.admin.username)

        if (admin == null) {
            val newAdmin =
                UserDocument(
                    username = seedersProperties.admin.username,
                    passcode = passwordEncoder.encode(seedersProperties.admin.passcode),
                    role = Role.ADMIN,
                )
            userDocumentRepository.save(newAdmin)
            println("Admin user created")
        } else {
            println("Admin user already exists")
        }

        // create idle room
        val idleRoom = roomDocumentRepository.findRoomById(seedersProperties.idle.id)

        if (idleRoom == null) {
            val newIdleRoom =
                RoomDocument(
                    id = seedersProperties.idle.id,
                    name = seedersProperties.idle.name,
                    passcode = passwordEncoder.encode(seedersProperties.idle.passcode),
                    archivedAt = null,
                )
            roomDocumentRepository.save(newIdleRoom)
            println("Idle room created")
        } else {
            println("Idle room already exists")
        }
    }
}
