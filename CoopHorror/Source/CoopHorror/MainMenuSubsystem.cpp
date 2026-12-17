#include "MainMenuSubsystem.h"

#include "Engine/GameViewportClient.h"
#include "Engine/Texture2D.h"
#include "Engine/World.h"
#include "Fonts/CompositeFont.h"
#include "Widgets/SLeafWidget.h"
#include "GameFramework/GameUserSettings.h"
#include "GameFramework/PlayerController.h"
#include "ImageUtils.h"
#include "Kismet/GameplayStatics.h"
#include "Kismet/KismetSystemLibrary.h"
#include "Rendering/DrawElements.h"
#include "Styling/CoreStyle.h"
#include "Widgets/Input/SButton.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/SOverlay.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/Layout/SScaleBox.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/Text/STextBlock.h"

namespace
{
class SMenuLogo : public SLeafWidget
{
public:
	SLATE_BEGIN_ARGS(SMenuLogo) {}
	SLATE_END_ARGS()

	void Construct(const FArguments&, UTexture2D* Texture)
	{
		Brush.SetResourceObject(Texture);
		Brush.DrawAs = ESlateBrushDrawType::Image;
		ForceVolatile(true);
	}

	virtual FVector2D ComputeDesiredSize(float) const override { return {720, 240}; }

	virtual int32 OnPaint(const FPaintArgs&, const FGeometry& Geometry, const FSlateRect&,
		FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle&, bool) const override
	{
		const FVector2f Size = Geometry.GetLocalSize();
		const double Phase = FMath::Fmod(FPlatformTime::Seconds(), 4.7);
		const int32 Frame = int32(Phase * 30);
		const bool Burst = Frame < 6 || Frame == 9 || Frame == 75;
		const int32 Count = Burst ? 32 : 1;
		FRandomStream Random(Frame);
		for (int32 i = 0; i < Count; ++i)
		{
			const float Top = float(i) / Count;
			const float Bottom = float(i + 1) / Count;
			const float Offset = Burst && Random.FRand() < 0.28f ? Random.FRandRange(-18, 18) : 0;
			FSlateBrush Slice = Brush;
			Slice.SetUVRegion(FBox2f(FVector2f(0, Top), FVector2f(1, Bottom)));
			auto Draw = [&](float X, FLinearColor Tint)
			{
				const auto Rect = Geometry.ToPaintGeometry(FVector2f(Size.X, Size.Y / Count),
					FSlateLayoutTransform(FVector2f(X, Size.Y * Top)));
				FSlateDrawElement::MakeBox(Out, Layer, Rect, &Slice, ESlateDrawEffect::NoPixelSnapping, Tint);
			};
			if (Offset != 0)
			{
				Draw(Offset - 5, {1, 0, 0, .65f});
				Draw(Offset + 5, {0, 1, 1, .65f});
			}
			Draw(Offset, FLinearColor::White);
		}
		return Layer;
	}

private:
	FSlateBrush Brush;
};

class SBackroomsMenu : public SCompoundWidget
{
	enum class EPage { Main, Lobby, Settings };
	EPage Page = EPage::Main;
	TWeakObjectPtr<APlayerController> Player;
	FSlateFontInfo Font;
	bool bConfirmExit = false;
	TSharedPtr<SButton> CancelButton;
	TSharedPtr<SButton> ExitButton;

	FReply ShowExitPrompt(bool bShow)
	{
		bConfirmExit = bShow;
		return FReply::Handled().SetUserFocus((bShow ? CancelButton : ExitButton).ToSharedRef());
	}

	FText Label(int32 Index) const
	{
		if (Page == EPage::Main)
			return FText::FromString(Index == 0 ? TEXT("Лобби") : Index == 1 ? TEXT("Настройки") : TEXT("Выход"));
		if (Index == 2)
			return FText::FromString(TEXT("Назад"));
		if (Page == EPage::Lobby)
			return FText::FromString(TEXT("Создать лобби"));
		const auto* Settings = UGameUserSettings::GetGameUserSettings();
		if (Index == 0)
			return FText::FromString(Settings->IsVSyncEnabled() ? TEXT("VSync  Вкл") : TEXT("VSync  Выкл"));
		const int32 Limit = FMath::RoundToInt(Settings->GetFrameRateLimit());
		return FText::FromString(Limit > 0 ? FString::Printf(TEXT("FPS  %d"), Limit) : FString(TEXT("FPS  Без лимита")));
	}

	FReply Click(int32 Index)
	{
		auto* PC = Player.Get();
		if (!PC) return FReply::Unhandled();
		if (bConfirmExit)
		{
			if (Index == 3)
				UKismetSystemLibrary::QuitGame(PC, PC, EQuitPreference::Quit, false);
			return ShowExitPrompt(false);
		}
		if (Page == EPage::Main)
		{
			if (Index == 2) return ShowExitPrompt(true);
			Page = Index == 0 ? EPage::Lobby : EPage::Settings;
		}
		else if (Index == 2)
			Page = EPage::Main;
		else if (Page == EPage::Lobby)
			UGameplayStatics::OpenLevel(PC, TEXT("/Game/Backrooms/Lvl_Layer0"), true, TEXT("listen"));
		else
		{
			auto* Settings = UGameUserSettings::GetGameUserSettings();
			if (Index == 0)
				Settings->SetVSyncEnabled(!Settings->IsVSyncEnabled());
			else
			{
				const float Limit = Settings->GetFrameRateLimit();
				Settings->SetFrameRateLimit(Limit < 60 ? 60 : Limit < 120 ? 120 : 0);
			}
			Settings->ApplyNonResolutionSettings();
			Settings->SaveSettings();
		}
		return FReply::Handled();
	}

	TSharedRef<SButton> Button(int32 Index)
	{
		TSharedRef<SButton> Row = SNew(SButton)
			.ButtonStyle(FCoreStyle::Get(), "NoBorder")
			.ContentPadding(FMargin(8, 10))
			.HAlign(HAlign_Left)
			.Cursor(EMouseCursor::Hand)
			.OnClicked(this, &SBackroomsMenu::Click, Index);
		if (Index == 1)
			Row->SetVisibility(TAttribute<EVisibility>::CreateLambda([this]()
			{
				return Page == EPage::Lobby ? EVisibility::Collapsed : EVisibility::Visible;
			}));
		TWeakPtr<SButton> WeakRow = Row;
		Row->SetContent(SNew(STextBlock)
			.Font(Font)
			.Text_Lambda([this, Index]()
			{
				if (Index == 3) return FText::FromString(TEXT("Да"));
				if (Index == 4) return FText::FromString(TEXT("Нет"));
				return Label(Index);
			})
			.ShadowOffset(FVector2D(3, 3))
			.ShadowColorAndOpacity(FLinearColor::Black)
			.ColorAndOpacity_Lambda([WeakRow]() -> FSlateColor
			{
				auto Widget = WeakRow.Pin();
				return Widget && (Widget->IsHovered() || Widget->HasKeyboardFocus())
					? FLinearColor(1, .77f, .03f) : FLinearColor::White;
			}));
		return Row;
	}

	TSharedRef<SWidget> ExitPrompt()
	{
		CancelButton = Button(4);
		return SNew(SBorder)
			.Visibility_Lambda([this]() { return bConfirmExit ? EVisibility::Visible : EVisibility::Collapsed; })
			.BorderImage(FCoreStyle::Get().GetBrush("WhiteBrush"))
			.BorderBackgroundColor(FLinearColor(0, 0, 0, .55f))
			.HAlign(HAlign_Center).VAlign(VAlign_Center)
			[
				SNew(SBorder)
				.BorderImage(FCoreStyle::Get().GetBrush("WhiteBrush"))
				.BorderBackgroundColor(FLinearColor(1, .77f, .03f)).Padding(2)
				[
					SNew(SBorder)
					.BorderImage(FCoreStyle::Get().GetBrush("WhiteBrush"))
					.BorderBackgroundColor(FLinearColor(.018f, .014f, .006f)).Padding(FMargin(60, 36))
					[
						SNew(SVerticalBox)
						+ SVerticalBox::Slot().AutoHeight()
						[ SNew(STextBlock).Font(Font).Text(FText::FromString(TEXT("Вы хотите выйти?"))).ColorAndOpacity(FLinearColor::White) ]
						+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center).Padding(0, 24, 0, 0)
						[
							SNew(SHorizontalBox)
							+ SHorizontalBox::Slot().AutoWidth().Padding(36, 0) [ Button(3) ]
							+ SHorizontalBox::Slot().AutoWidth().Padding(36, 0) [ CancelButton.ToSharedRef() ]
						]
					]
				]
			];
	}

public:
	SLATE_BEGIN_ARGS(SBackroomsMenu) {}
	SLATE_END_ARGS()

	virtual bool SupportsKeyboardFocus() const override { return true; }

	virtual FReply OnKeyDown(const FGeometry& Geometry, const FKeyEvent& Key) override
	{
		if (bConfirmExit && Key.GetKey() == EKeys::Escape) return ShowExitPrompt(false);
		return SCompoundWidget::OnKeyDown(Geometry, Key);
	}

	void Construct(const FArguments&, APlayerController* PC, UTexture2D* Texture, const FString& Directory)
	{
		Player = PC;
		const auto Typeface = MakeShared<FCompositeFont>(FName(TEXT("Regular")), Directory / TEXT("erin-mono.ttf"),
			EFontHinting::Monochrome, EFontLoadingPolicy::LazyLoad);
		Font = FSlateFontInfo(Typeface, 36);
		Font.OutlineSettings.OutlineSize = 2;
		ExitButton = Button(2);
		ChildSlot
		[
			SNew(SOverlay)
			+ SOverlay::Slot()
			[
				SNew(SScaleBox).Stretch(EStretch::ScaleToFit).HAlign(HAlign_Left)
				.IsEnabled_Lambda([this]() { return !bConfirmExit; })
				[
					SNew(SBox).WidthOverride(1600).HeightOverride(900)
					.HAlign(HAlign_Left).VAlign(VAlign_Top).Padding(FMargin(80, 54, 0, 0))
					[
						SNew(SVerticalBox)
						+ SVerticalBox::Slot().AutoHeight().Padding(0, 0, 0, 94)
						[ SNew(SMenuLogo, Texture) ]
						+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Left).Padding(32, 4) [ Button(0) ]
						+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Left).Padding(32, 4) [ Button(1) ]
						+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Left).Padding(32, 4) [ ExitButton.ToSharedRef() ]
					]
				]
			]
			+ SOverlay::Slot()
			[ ExitPrompt() ]
		];
	}
};
}

void UMainMenuSubsystem::OnWorldBeginPlay(UWorld& World)
{
	Super::OnWorldBeginPlay(World);
	if (UGameplayStatics::GetCurrentLevelName(&World, true) != TEXT("Lvl_MainMenu")) return;
	auto* PC = World.GetFirstPlayerController();
	auto* Client = World.GetGameViewport();
	if (!PC || !PC->IsLocalController() || !Client) return;

	const FString Directory = FPaths::ProjectContentDir() / TEXT("Menu/Interface");
	Logo = FImageUtils::ImportFileAsTexture2D(Directory / TEXT("Logo.png"));
	if (!ensure(Logo)) return;
	Owner = PC;
	Viewport = Client;
	Menu = SNew(SBackroomsMenu, PC, Logo.Get(), Directory);
	Client->AddViewportWidgetContent(Menu.ToSharedRef(), 10);
	PC->SetShowMouseCursor(true);
	PC->SetInputMode(FInputModeUIOnly().SetWidgetToFocus(Menu).SetLockMouseToViewportBehavior(EMouseLockMode::DoNotLock));
	UE_LOG(LogTemp, Display, TEXT("Main menu ready on %s"), *World.GetName());
}

void UMainMenuSubsystem::OnWorldEndPlay(UWorld& World)
{
	if (Menu && Viewport.IsValid()) Viewport->RemoveViewportWidgetContent(Menu.ToSharedRef());
	Menu.Reset();
	if (Owner.IsValid())
	{
		Owner->SetShowMouseCursor(false);
		Owner->SetInputMode(FInputModeGameOnly());
	}
	Super::OnWorldEndPlay(World);
}
