// ============================================================
// GAME FORGE AGI — UE5 Character Template
// AGENT-007: Character Forge + AGENT-010: Gameplay Engineer
// Template AAA: Movement, Combat, Abilities, Stats.
// ============================================================

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "AbilitySystemInterface.h"
#include "GameplayTagContainer.h"
#include "InputActionValue.h"
#include "ForgeCharacter.generated.h"

class UCameraComponent;
class USpringArmComponent;
class UInputMappingContext;
class UInputAction;
class UAbilitySystemComponent;

DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FOnHealthChanged, float, NewHealth, float, MaxHealth);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FOnStaminaChanged, float, NewStamina, float, MaxStamina);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FOnCharacterDeath, AForgeCharacter*, Character);

UENUM(BlueprintType)
enum class ECharacterState : uint8
{
    Idle UMETA(DisplayName = "Idle"),
    Walking UMETA(DisplayName = "Walking"),
    Running UMETA(DisplayName = "Running"),
    Sprinting UMETA(DisplayName = "Sprinting"),
    Jumping UMETA(DisplayName = "Jumping"),
    Falling UMETA(DisplayName = "Falling"),
    Attacking UMETA(DisplayName = "Attacking"),
    Blocking UMETA(DisplayName = "Blocking"),
    Dodging UMETA(DisplayName = "Dodging"),
    Dead UMETA(DisplayName = "Dead")
};

UENUM(BlueprintType)
enum class ECombatStance : uint8
{
    Unarmed, OneHanded, TwoHanded, Ranged, Magic
};

USTRUCT(BlueprintType)
struct FCharacterStats
{
    GENERATED_BODY()
    UPROPERTY(EditAnywhere, BlueprintReadWrite) float MaxHealth = 100.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite) float CurrentHealth = 100.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite) float MaxStamina = 100.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite) float CurrentStamina = 100.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite) float AttackDamage = 25.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite) float Defense = 10.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite) float MoveSpeed = 600.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite) float SprintSpeedMultiplier = 1.6f;
};

USTRUCT(BlueprintType)
struct FCombatCombo
{
    GENERATED_BODY()
    UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 CurrentCombo = 0;
    UPROPERTY(EditAnywhere, BlueprintReadWrite) int32 MaxCombo = 4;
    UPROPERTY(EditAnywhere, BlueprintReadWrite) float ComboWindow = 1.5f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite) float LastAttackTime = 0.f;
    bool IsComboActive(float Now) const { return (Now - LastAttackTime) < ComboWindow; }
};

UCLASS(config=Game, Blueprintable, BlueprintType)
class YOURGAME_API AForgeCharacter : public ACharacter, public IAbilitySystemInterface
{
    GENERATED_BODY()

public:
    AForgeCharacter(const FObjectInitializer& ObjectInitializer);

protected:
    virtual void BeginPlay() override;
    virtual void Tick(float DeltaTime) override;
    virtual void SetupPlayerInputComponent(UInputComponent* PlayerInputComponent) override;

public:
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Camera") UCameraComponent* FollowCamera;
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Camera") USpringArmComponent* CameraBoom;
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "GAS") UAbilitySystemComponent* AbilitySystemComponent;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Input") UInputMappingContext* DefaultMappingContext;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Input") UInputAction* MoveAction;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Input") UInputAction* LookAction;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Input") UInputAction* JumpAction;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Input") UInputAction* SprintAction;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Input") UInputAction* AttackAction;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Input") UInputAction* DodgeAction;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Input") UInputAction* BlockAction;
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Input") UInputAction* InteractAction;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Stats") FCharacterStats Stats;
    UPROPERTY(BlueprintReadOnly, Category = "State") ECharacterState CurrentState;
    UPROPERTY(BlueprintReadOnly, Category = "Combat") ECombatStance CombatStance;
    UPROPERTY(BlueprintReadOnly, Category = "Combat") FCombatCombo ComboSystem;

    UPROPERTY(BlueprintAssignable) FOnHealthChanged OnHealthChanged;
    UPROPERTY(BlueprintAssignable) FOnStaminaChanged OnStaminaChanged;
    UPROPERTY(BlueprintAssignable) FOnCharacterDeath OnCharacterDeath;

    virtual UAbilitySystemComponent* GetAbilitySystemComponent() const override;

    UFUNCTION(BlueprintCallable) void ApplyDamage(float Amount, AActor* Instigator);
    UFUNCTION(BlueprintCallable) void Heal(float Amount);
    UFUNCTION(BlueprintPure) float GetHealthPercent() const;
    UFUNCTION(BlueprintPure) bool IsAlive() const;

    UFUNCTION(BlueprintCallable) bool ConsumeStamina(float Amount);
    UFUNCTION(BlueprintPure) float GetStaminaPercent() const;

    UFUNCTION(BlueprintCallable) void StartAttack();
    UFUNCTION(BlueprintCallable) void OnAttackHit(AActor* HitActor, FVector HitLocation);
    UFUNCTION(BlueprintCallable) void StartBlock();
    UFUNCTION(BlueprintCallable) void StopBlock();
    UFUNCTION(BlueprintCallable) void PerformDodge();

    UFUNCTION(BlueprintCallable) void SetCharacterState(ECharacterState NewState);
    UFUNCTION(BlueprintPure) bool IsInState(ECharacterState State) const;

protected:
    void Move(const FInputActionValue& Value);
    void Look(const FInputActionValue& Value);
    void StartJump();
    void StopJump();
    void StartSprint();
    void StopSprint();
    void OnAttackInput();
    void OnDodgeInput();
    void OnBlockPressed();
    void OnBlockReleased();
    void OnInteract();

private:
    bool bIsSprinting = false;
    bool bIsBlocking = false;
    bool bIsAttacking = false;
    bool bCanAttack = true;
    bool bCanDodge = true;

    float AttackCooldown = 0.4f;
    float DodgeCooldown = 0.8f;
    float StaminaRegenRate = 20.f;
    float StaminaRegenDelay = 2.f;
    float LastStaminaUseTime = 0.f;

    FTimerHandle AttackCooldownTimer;
    FTimerHandle DodgeCooldownTimer;
    FTimerHandle DeathTimer;

    void InitializeComponents();
    void HandleStaminaRegen(float DeltaTime);
    void HandleSprintStamina(float DeltaTime);
    void UpdateCharacterState();
    void Die();
    void ResetAttackCooldown();
    void ResetDodgeCooldown();
    float CalculateDamageWithCombo(float BaseDamage) const;

    void PlayAttackEffect(int32 ComboIndex);
    void PlayDamageEffect(float DamageAmount, FVector HitLocation);
    void PlayDeathEffect();
};
