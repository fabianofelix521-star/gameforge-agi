--[[
    GAME FORGE AGI — Combat System Template
    AGENT-018: Roblox Specialist
    Sistema completo: Hitbox, Damage, Stamina, Combo, Knockback, VFX/SFX.
--]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Players = game:GetService("Players")
local TweenService = game:GetService("TweenService")
local Debris = game:GetService("Debris")

local Remotes = ReplicatedStorage:WaitForChild("Remotes")

local COMBAT_CONFIG = {
    BASE_DAMAGE = 25,
    CRITICAL_MULTIPLIER = 2.0,
    CRITICAL_CHANCE = 0.15,
    ATTACK_COOLDOWN = 0.5,
    COMBO_WINDOW = 1.2,
    MAX_COMBO = 3,
    MELEE_RANGE = 8,
    HITBOX_SIZE = Vector3.new(5, 5, 8),
    KNOCKBACK_FORCE = 50,
    KNOCKBACK_DURATION = 0.3,
    ATTACK_STAMINA_COST = 15,
    BLOCK_STAMINA_COST = 10,
    STAMINA_REGEN_RATE = 20,
    MAX_STAMINA = 100,
}

local CombatState = {}

-- ============================================================
-- HITBOX
-- ============================================================
local HitboxModule = {}

function HitboxModule.Create(character, config)
    local rootPart = character:FindFirstChild("HumanoidRootPart")
    if not rootPart then return {} end
    local hitboxCFrame = rootPart.CFrame * CFrame.new(0, 0, -config.HITBOX_SIZE.Z / 2)
    local overlapParams = OverlapParams.new()
    overlapParams.FilterDescendantsInstances = {character}
    overlapParams.FilterType = Enum.RaycastFilterType.Exclude
    local parts = workspace:GetPartBoundsInBox(hitboxCFrame, config.HITBOX_SIZE, overlapParams)
    local hitChars, checked = {}, {}
    for _, part in ipairs(parts) do
        local hitChar = part:FindFirstAncestorOfClass("Model")
        if hitChar and not checked[hitChar] then
            local humanoid = hitChar:FindFirstChildOfClass("Humanoid")
            if humanoid and humanoid.Health > 0 then
                checked[hitChar] = true
                table.insert(hitChars, hitChar)
            end
        end
    end
    return hitChars
end

function HitboxModule.Visualize(character, config, duration)
    if not RunService:IsStudio() then return end
    local rootPart = character:FindFirstChild("HumanoidRootPart")
    if not rootPart then return end
    local debugBox = Instance.new("Part")
    debugBox.Size = config.HITBOX_SIZE
    debugBox.CFrame = rootPart.CFrame * CFrame.new(0, 0, -config.HITBOX_SIZE.Z / 2)
    debugBox.Anchored = true
    debugBox.CanCollide = false
    debugBox.BrickColor = BrickColor.new("Bright red")
    debugBox.Material = Enum.Material.ForceField
    debugBox.Transparency = 0.5
    debugBox.Parent = workspace
    Debris:AddItem(debugBox, duration or 0.2)
end

-- ============================================================
-- DANO
-- ============================================================
local DamageModule = {}

function DamageModule.Calculate(attacker, config)
    local damage = config.BASE_DAMAGE
    local isCritical = math.random() < config.CRITICAL_CHANCE
    if isCritical then damage = damage * config.CRITICAL_MULTIPLIER end
    local variance = damage * 0.1
    damage = damage + math.random(-variance, variance)
    return { amount = math.floor(damage), isCritical = isCritical }
end

function DamageModule.Apply(target, damageData, attacker)
    if not RunService:IsServer() then
        warn("[Combat] DamageModule.Apply deve rodar no servidor!")
        return false
    end
    local humanoid = target:FindFirstChildOfClass("Humanoid")
    if not humanoid or humanoid.Health <= 0 then return false end
    humanoid:TakeDamage(damageData.amount)
    DamageModule.ApplyKnockback(target, attacker)
    Remotes.DamageEvent:FireAllClients(target, damageData)
    return true
end

function DamageModule.ApplyKnockback(target, attacker)
    local targetRoot = target:FindFirstChild("HumanoidRootPart")
    local attackerRoot = attacker:FindFirstChild("HumanoidRootPart")
    if not targetRoot or not attackerRoot then return end
    local direction = (targetRoot.Position - attackerRoot.Position).Unit
    local knockback = direction * COMBAT_CONFIG.KNOCKBACK_FORCE
    local attachment = Instance.new("Attachment")
    attachment.Parent = targetRoot
    local lv = Instance.new("LinearVelocity")
    lv.Attachment0 = attachment
    lv.VectorVelocity = knockback + Vector3.new(0, 20, 0)
    lv.MaxForce = math.huge
    lv.Parent = targetRoot
    Debris:AddItem(lv, COMBAT_CONFIG.KNOCKBACK_DURATION)
    Debris:AddItem(attachment, COMBAT_CONFIG.KNOCKBACK_DURATION + 0.1)
end

-- ============================================================
-- STAMINA
-- ============================================================
local StaminaModule = {}

function StaminaModule.Init(player)
    CombatState[player.UserId] = CombatState[player.UserId] or {}
    CombatState[player.UserId].stamina = COMBAT_CONFIG.MAX_STAMINA
end

function StaminaModule.HasEnough(player, cost)
    local s = CombatState[player.UserId]
    return s and s.stamina >= cost
end

function StaminaModule.Consume(player, cost)
    local s = CombatState[player.UserId]
    if s then
        s.stamina = math.max(0, s.stamina - cost)
        Remotes.StaminaUpdate:FireClient(player, s.stamina)
    end
end

function StaminaModule.Regen(player, delta)
    local s = CombatState[player.UserId]
    if s then
        s.stamina = math.min(COMBAT_CONFIG.MAX_STAMINA,
            s.stamina + (COMBAT_CONFIG.STAMINA_REGEN_RATE * delta))
    end
end

-- ============================================================
-- COMBO
-- ============================================================
local ComboModule = {}

function ComboModule.Init(player)
    CombatState[player.UserId] = CombatState[player.UserId] or {}
    CombatState[player.UserId].combo = 0
    CombatState[player.UserId].lastAttack = 0
    CombatState[player.UserId].lastHit = 0
end

function ComboModule.Update(player)
    local s = CombatState[player.UserId]
    if not s then return 1 end
    local now = tick()
    if now - s.lastAttack > COMBAT_CONFIG.COMBO_WINDOW then s.combo = 0 end
    s.combo = math.min(s.combo + 1, COMBAT_CONFIG.MAX_COMBO)
    s.lastAttack = now
    return s.combo
end

function ComboModule.GetDamageMultiplier(combo)
    local multipliers = {1.0, 1.15, 1.35}
    return multipliers[combo] or 1.0
end

-- ============================================================
-- SERVIDOR
-- ============================================================
if RunService:IsServer() then
    Players.PlayerAdded:Connect(function(player)
        StaminaModule.Init(player)
        ComboModule.Init(player)
    end)
    Players.PlayerRemoving:Connect(function(player)
        CombatState[player.UserId] = nil
    end)

    Remotes.AttackRequest.OnServerEvent:Connect(function(player, attackType)
        local character = player.Character
        if not character then return end
        local s = CombatState[player.UserId]
        if not s then return end
        local now = tick()
        if now - (s.lastHit or 0) < COMBAT_CONFIG.ATTACK_COOLDOWN then return end
        if not StaminaModule.HasEnough(player, COMBAT_CONFIG.ATTACK_STAMINA_COST) then
            Remotes.NoStamina:FireClient(player); return
        end
        s.lastHit = now
        StaminaModule.Consume(player, COMBAT_CONFIG.ATTACK_STAMINA_COST)
        local combo = ComboModule.Update(player)
        local mult = ComboModule.GetDamageMultiplier(combo)
        local hitChars = HitboxModule.Create(character, COMBAT_CONFIG)
        HitboxModule.Visualize(character, COMBAT_CONFIG)
        local hitCount = 0
        for _, hitChar in ipairs(hitChars) do
            if hitCount >= 3 then break end
            local dmg = DamageModule.Calculate(character, COMBAT_CONFIG)
            dmg.amount = math.floor(dmg.amount * mult)
            dmg.combo = combo
            if DamageModule.Apply(hitChar, dmg, character) then hitCount += 1 end
        end
        Remotes.AttackConfirmed:FireClient(player, combo, hitCount > 0)
    end)

    RunService.Heartbeat:Connect(function(delta)
        for userId, _ in pairs(CombatState) do
            local p = Players:GetPlayerByUserId(userId)
            if p then StaminaModule.Regen(p, delta) end
        end
    end)
end

-- ============================================================
-- CLIENTE
-- ============================================================
if RunService:IsClient() then
    local LocalPlayer = Players.LocalPlayer
    local UIS = game:GetService("UserInputService")

    UIS.InputBegan:Connect(function(input, processed)
        if processed then return end
        if input.KeyCode == Enum.KeyCode.E
           or input.UserInputType == Enum.UserInputType.MouseButton1 then
            Remotes.AttackRequest:FireServer("melee")
        end
    end)

    Remotes.DamageEvent.OnClientEvent:Connect(function(target, dmg)
        if not target then return end
        local rootPart = target:FindFirstChild("HumanoidRootPart")
        if not rootPart then return end
        local billboard = Instance.new("BillboardGui")
        billboard.Size = UDim2.new(0, 100, 0, 50)
        billboard.StudsOffset = Vector3.new(0, 3, 0)
        billboard.Adornee = rootPart
        billboard.Parent = rootPart
        local label = Instance.new("TextLabel")
        label.Size = UDim2.fromScale(1, 1)
        label.BackgroundTransparency = 1
        label.Text = dmg.isCritical and ("💥 " .. dmg.amount .. "!") or tostring(dmg.amount)
        label.TextColor3 = dmg.isCritical and Color3.fromRGB(255, 100, 0) or Color3.fromRGB(255, 255, 255)
        label.TextScaled = true
        label.Font = Enum.Font.GothamBold
        label.Parent = billboard
        TweenService:Create(label, TweenInfo.new(1, Enum.EasingStyle.Quad),
            {TextTransparency = 1}):Play()
        Debris:AddItem(billboard, 1.2)
    end)

    Remotes.NoStamina.OnClientEvent:Connect(function()
        print("[Combat] Sem stamina!")
    end)
end

return {
    Config = COMBAT_CONFIG,
    Hitbox = HitboxModule,
    Damage = DamageModule,
    Stamina = StaminaModule,
    Combo = ComboModule,
}
