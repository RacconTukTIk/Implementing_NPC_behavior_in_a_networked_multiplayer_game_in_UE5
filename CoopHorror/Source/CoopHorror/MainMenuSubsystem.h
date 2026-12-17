#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "MainMenuSubsystem.generated.h"

UCLASS()
class UMainMenuSubsystem : public UWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual void OnWorldBeginPlay(UWorld& World) override;
	virtual void OnWorldEndPlay(UWorld& World) override;

private:
	UPROPERTY(Transient)
	TObjectPtr<UTexture2D> Logo;

	TSharedPtr<SWidget> Menu;
	TWeakObjectPtr<APlayerController> Owner;
	TWeakObjectPtr<UGameViewportClient> Viewport;
};
