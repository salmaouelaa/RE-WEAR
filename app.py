import streamlit as st
import pandas as pd
import plotly.express as px

from gemini_services import (
    analyze_wardrobe,
    generate_outfits,
    should_buy
)


# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="RE:WEAR",
    page_icon="♻️",
    layout="wide"
)


# =========================================================
# CUSTOM CSS
# =========================================================

st.markdown(
    """
    <style>

    .main-title {
        font-size: 42px;
        font-weight: 800;
        margin-bottom: 0;
    }

    .subtitle {
        font-size: 18px;
        color: #666;
        margin-bottom: 30px;
    }

    .metric-card {
        padding: 20px;
        border-radius: 15px;
        background-color: #f7f7f7;
        text-align: center;
    }

    .outfit-card {
        padding: 20px;
        border-radius: 15px;
        background-color: #f7f7f7;
        margin-bottom: 15px;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# =========================================================
# SESSION STATE
# =========================================================

if "wardrobe" not in st.session_state:
    st.session_state.wardrobe = []

if "outfits" not in st.session_state:
    st.session_state.outfits = []

if "wardrobe_analyzed" not in st.session_state:
    st.session_state.wardrobe_analyzed = False


# =========================================================
# SIDEBAR
# =========================================================

st.sidebar.title("♻️ RE:WEAR")

st.sidebar.caption(
    "Consume less. Wear more."
)

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "My Wardrobe",
        "Should I Buy?"
    ]
)


# =========================================================
# DASHBOARD
# =========================================================

if page == "Dashboard":

    st.markdown(
        '<p class="main-title">♻️ RE:WEAR</p>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<p class="subtitle">Consume less. Wear more.</p>',
        unsafe_allow_html=True
    )

    wardrobe = st.session_state.wardrobe
    outfits = st.session_state.outfits

    number_items = len(wardrobe)
    number_outfits = len(outfits)

    # Calculate categories
    if wardrobe:

        categories = [
            item.get("category", "Other")
            for item in wardrobe
        ]

        category_counts = pd.Series(categories).value_counts()

        # Number of unique items used by generated outfits
        used_items = set()

        for outfit in outfits:

            for item in outfit.get("items", []):

                used_items.add(item.lower())

        # Simple utilization estimate
        if number_items > 0:

            utilization = min(
                100,
                round(
                    len(used_items) / number_items * 100
                )
            )

        else:
            utilization = 0

    else:

        category_counts = pd.Series(dtype=int)
        utilization = 0


    # -----------------------------------------------------
    # METRICS
    # -----------------------------------------------------

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "👗 Wardrobe Items",
            number_items
        )

    with col2:
        st.metric(
            "✨ Outfits Created",
            number_outfits
        )

    with col3:
        st.metric(
            "♻️ Wardrobe Utilization",
            f"{utilization}%"
        )

    with col4:
        st.metric(
            "🛒 Purchases Avoided",
            "—"
        )


    st.divider()


    # -----------------------------------------------------
    # EMPTY STATE
    # -----------------------------------------------------

    if not wardrobe:

        st.info(
            "Your wardrobe is empty. "
            "Go to 'My Wardrobe' and upload your clothes."
        )

    else:

        col1, col2 = st.columns(2)

        # -------------------------------------------------
        # CATEGORY CHART
        # -------------------------------------------------

        with col1:

            st.subheader(
                "👗 Your Wardrobe"
            )

            chart_data = (
                category_counts
                .reset_index()
            )

            chart_data.columns = [
                "Category",
                "Count"
            ]

            fig = px.bar(
                chart_data,
                x="Category",
                y="Count",
                title="Clothing by Category"
            )

            st.plotly_chart(
                fig,
                width="stretch"
            )


        # -------------------------------------------------
        # AI INSIGHT
        # -------------------------------------------------

        with col2:

            st.subheader(
                "💡 Sustainable Insight"
            )

            if utilization >= 80:

                message = (
                    "Great job! Your wardrobe is highly "
                    "utilized. Keep experimenting with "
                    "different combinations before buying "
                    "something new."
                )

            elif utilization >= 50:

                message = (
                    "Your wardrobe has unused potential. "
                    "Try creating more combinations from "
                    "your existing pieces."
                )

            else:

                message = (
                    "A large part of your wardrobe is not "
                    "being used in your current outfits. "
                    "Try RE:WEAR before your next purchase."
                )

            st.success(message)


    st.divider()

    st.subheader(
        "🌱 The RE:WEAR Principle"
    )

    st.markdown(
        """
        **Buy less → Use more → Create more value.**

        RE:WEAR helps people discover the potential of
        products they already own before making another
        purchase.
        """
    )


# =========================================================
# MY WARDROBE
# =========================================================

elif page == "My Wardrobe":

    st.title("👗 My Wardrobe")

    st.write(
        "Upload photos of your clothes and let AI "
        "build your digital wardrobe."
    )

    uploaded_files = st.file_uploader(
        "Upload clothing photos",
        type=[
            "jpg",
            "jpeg",
            "png",
            "webp"
        ],
        accept_multiple_files=True
    )


    # -----------------------------------------------------
    # PREVIEW IMAGES
    # -----------------------------------------------------

    if uploaded_files:

        st.subheader("📸 Uploaded Clothes")

        cols = st.columns(
            min(len(uploaded_files), 4)
        )

        for i, image in enumerate(uploaded_files):

            with cols[i % len(cols)]:

                st.image(
                    image,
                    width="stretch"
                )


    # -----------------------------------------------------
    # ANALYZE BUTTON
    # -----------------------------------------------------

    if uploaded_files:

        if st.button(
            "🤖 Analyze My Wardrobe",
            type="primary"
        ):

            with st.spinner(
                "Gemini is analyzing your clothes..."
            ):

                try:

                    wardrobe = analyze_wardrobe(
                        uploaded_files
                    )

                    st.session_state.wardrobe = wardrobe
                    st.session_state.outfits = []
                    st.session_state.wardrobe_analyzed = True

                    st.success(
                        f"Detected {len(wardrobe)} clothing items!"
                    )

                except Exception as e:

                    st.error(
                        f"Something went wrong: {e}"
                    )


    # -----------------------------------------------------
    # SHOW WARDROBE
    # -----------------------------------------------------

    if st.session_state.wardrobe:

        st.divider()

        st.subheader(
            "🧠 AI Detected Wardrobe"
        )

        wardrobe_df = pd.DataFrame(
            st.session_state.wardrobe
        )

        st.dataframe(
            wardrobe_df,
            width="stretch",
            hide_index=True
        )


        # -------------------------------------------------
        # GENERATE OUTFITS
        # -------------------------------------------------

        st.divider()

        st.subheader(
            "✨ Create More Outfits"
        )

        number_of_outfits = st.slider(
            "Number of outfits",
            min_value=3,
            max_value=10,
            value=6
        )

        if st.button(
            "✨ Generate Outfits",
            type="primary"
        ):

            with st.spinner(
                "AI stylist is creating outfits..."
            ):

                try:

                    outfits = generate_outfits(
                        st.session_state.wardrobe,
                        number_of_outfits
                    )

                    st.session_state.outfits = outfits

                    st.success(
                        f"Created {len(outfits)} outfits!"
                    )

                except Exception as e:

                    st.error(
                        f"Something went wrong: {e}"
                    )


    # -----------------------------------------------------
    # DISPLAY OUTFITS
    # -----------------------------------------------------

    if st.session_state.outfits:

        st.divider()

        st.subheader(
            "✨ Your New Outfits"
        )

        for i, outfit in enumerate(
            st.session_state.outfits
        ):

            with st.container():

                st.markdown(
                    f"""
                    <div class="outfit-card">

                    <h3>
                    {i + 1}. {outfit.get("name", "Outfit")}
                    </h3>

                    <b>Occasion:</b>
                    {outfit.get("occasion", "Everyday")}

                    <br><br>

                    <b>Style:</b>
                    {outfit.get("style", "")}

                    <br><br>

                    <b>Items:</b>
                    {" • ".join(outfit.get("items", []))}

                    <br><br>

                    {outfit.get("explanation", "")}

                    </div>
                    """,
                    unsafe_allow_html=True
                )


# =========================================================
# SHOULD I BUY?
# =========================================================

elif page == "Should I Buy?":

    st.title("🛒 Should I Buy This?")

    st.write(
        "Before buying something new, check whether "
        "your existing wardrobe can already do the job."
    )


    if not st.session_state.wardrobe:

        st.warning(
            "First analyze your wardrobe in "
            "'My Wardrobe'."
        )

    else:

        st.subheader(
            "📸 Upload the item you're considering"
        )

        product_image = st.file_uploader(
            "Product image",
            type=[
                "jpg",
                "jpeg",
                "png",
                "webp"
            ],
            accept_multiple_files=False
        )


        price = st.number_input(
            "Price of the item (DA)",
            min_value=0.0,
            value=5000.0,
            step=500.0
        )


        if product_image:

            st.image(
                product_image,
                width=300
            )


            if st.button(
                "🤖 Analyze Purchase",
                type="primary"
            ):

                with st.spinner(
                    "AI is analyzing whether you really need it..."
                ):

                    try:

                        result = should_buy(
                            product_image,
                            st.session_state.wardrobe,
                            price
                        )


                        st.divider()


                        # ---------------------------------
                        # VERDICT
                        # ---------------------------------

                        verdict = result.get(
                            "verdict",
                            "UNKNOWN"
                        )


                        if verdict == "BUY":

                            st.success(
                                "🟢 BUY — This item appears "
                                "to fill a genuine wardrobe gap."
                            )

                        else:

                            st.error(
                                "⚠️ DON'T BUY YET"
                            )


                        # ---------------------------------
                        # PRODUCT
                        # ---------------------------------

                        st.subheader(
                            "🔍 AI Analysis"
                        )

                        st.write(
                            result.get(
                                "reason",
                                ""
                            )
                        )


                        # ---------------------------------
                        # SIMILAR ITEMS
                        # ---------------------------------

                        similar = result.get(
                            "similar_existing_items",
                            []
                        )

                        if similar:

                            st.subheader(
                                "👗 Similar Items You Already Own"
                            )

                            for item in similar:

                                st.write(
                                    f"• {item}"
                                )


                        # ---------------------------------
                        # SAVINGS
                        # ---------------------------------

                        saved = result.get(
                            "estimated_money_saved",
                            0
                        )

                        if saved > 0:

                            st.metric(
                                "💰 Potential Money Saved",
                                f"{saved:,.0f} DA"
                            )


                        # ---------------------------------
                        # OUTFIT POTENTIAL
                        # ---------------------------------

                        potential_outfits = result.get(
                            "potential_outfits",
                            0
                        )

                        st.metric(
                            "✨ Existing Outfit Potential",
                            potential_outfits
                        )


                        # ---------------------------------
                        # RECOMMENDATION
                        # ---------------------------------

                        st.subheader(
                            "💡 Recommendation"
                        )

                        st.info(
                            result.get(
                                "recommendation",
                                "Use your existing wardrobe before buying."
                            )
                        )


                    except Exception as e:

                        st.error(
                            f"Something went wrong: {e}"
                        )




