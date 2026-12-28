namespace Markwardt.KingdomAction;

/// <summary>The player's campaigns, to go on with one of them or to give one up for a new one.</summary>
internal sealed partial class SlotsPanel : SheetPanel
{
    /// <summary>Builds the panel.</summary>
    /// <param name="kit">Everything the screens share.</param>
    /// <param name="isGivenUp">Whether the campaign that is picked is given up for a new one.</param>
    /// <param name="picked">What to do with the place that was picked.</param>
    /// <param name="left">What to do when the player goes back.</param>
    public SlotsPanel(GameKit kit, bool isGivenUp, Action<int> picked, Action left)
        : base(kit, isGivenUp ? "Give Up Which Campaign?" : "Load Campaign", left, 980)
    {
        this.isGivenUp = isGivenUp;
        this.picked = picked;

        if (isGivenUp)
        {
            Label words = kit.Bench.Passage("Every place is taken. Pick the campaign that the new one replaces.", 940, 22, kit.Ui.Ash);
            words.HorizontalAlignment = HorizontalAlignment.Center;
            Body.AddChild(words);
        }

        list = new VBoxContainer();
        list.AddThemeConstantOverride("separation", 10);
        Body.AddChild(list);
        back = Exit();
        Fill();
    }

    private readonly bool isGivenUp;
    private readonly Action<int> picked;
    private readonly VBoxContainer list;
    private readonly Button back;
    private readonly SpanText spans = new();
    private AskPanel? ask;

    /// <inheritdoc />
    protected override bool CanLeave => ask is null;

    /// <inheritdoc />
    public override void _Ready()
        => Aim();

    private void Fill()
    {
        Kit.Bench.Clear(list);

        for (int slot = 0; slot < Kit.Campaigns.Count; slot++)
        {
            int chosen = slot;

            if (Kit.Campaigns.Read(slot) is not { } campaign)
            {
                Button free = Kit.Bench.Plate("Empty", () => { }, 960, 84);
                free.Disabled = true;
                free.FocusMode = FocusModeEnum.None;
                list.AddChild(free);
                continue;
            }

            HBoxContainer row = new();
            row.AddThemeConstantOverride("separation", 10);
            list.AddChild(row);
            Button plate = Kit.Bench.Plate("", () => Pick(chosen, campaign), isGivenUp ? 960 : 790, 84);
            row.AddChild(plate);
            Label name = Kit.Bench.Heading(campaign.Name, 32);
            name.Position = new Vector2(48, 6);
            plate.AddChild(name);
            Label place = Kit.Bench.Text(Kit.Places[campaign.Point], 21);
            place.Position = new Vector2(50, 46);
            plate.AddChild(place);
            Label time = Kit.Bench.Text($"{Kit.Levels[campaign.Difficulty].Name}, {spans.Long(campaign.Seconds)}", 21);
            plate.AddChild(time);
            time.SetAnchorsAndOffsetsPreset(LayoutPreset.TopRight);
            time.OffsetLeft = -360;
            time.OffsetRight = -48;
            time.OffsetTop = 12;
            time.HorizontalAlignment = HorizontalAlignment.Right;
            Label date = Kit.Bench.Text(campaign.Saved.ToLocalTime().ToString("d MMMM yyyy, HH:mm", CultureInfo.InvariantCulture), 19, Kit.Ui.Ash);
            plate.AddChild(date);
            date.SetAnchorsAndOffsetsPreset(LayoutPreset.TopRight);
            date.OffsetLeft = -360;
            date.OffsetRight = -48;
            date.OffsetTop = 45;
            date.HorizontalAlignment = HorizontalAlignment.Right;

            if (!isGivenUp)
            {
                row.AddChild(Kit.Bench.Plate("Delete", () => Ask("Delete this campaign?", campaign, "Delete", () =>
                {
                    Kit.Campaigns.Delete(chosen);
                    Fill();
                    Drop();
                }), 160, 84));
            }
        }
    }

    private void Pick(int slot, Campaign campaign)
    {
        if (isGivenUp)
        {
            Ask("Give this campaign up?", campaign, "Give up", () => picked(slot));
        }
        else
        {
            picked(slot);
        }
    }

    private void Ask(string heading, Campaign campaign, string yes, Action agreed)
    {
        ask = new AskPanel(Kit, heading, $"{campaign.Name}, {Kit.Places[campaign.Point]}, {spans.Long(campaign.Seconds)}. This cannot be undone.", yes, agreed, Drop);
        AddChild(ask);
    }

    private void Drop()
    {
        ask?.QueueFree();
        ask = null;
        Aim();
    }

    private void Aim()
    {
        Button? first = list.GetChildren().OfType<HBoxContainer>().Select(row => row.GetChild<Button>(0)).FirstOrDefault();
        (first ?? back).GrabFocus();
    }
}
