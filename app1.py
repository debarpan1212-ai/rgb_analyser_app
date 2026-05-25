import streamlit as st
import cv2
import numpy as np
from streamlit_image_coordinates import streamlit_image_coordinates

# --- Navigation ---
st.sidebar.title("Navigation")
page = st.sidebar.radio("Go to", ["RGB Analyser", "Get Colour Code"])

# Helper function to convert RGB to Hex
def rgb_to_hex(r, g, b):
    return '#{:02x}{:02x}{:02x}'.format(r, g, b)

# --- PAGE 1: RGB ANALYSER ---
if page == "RGB Analyser":
    st.title("📊 RGB Percentage Analyser")
    uploaded_file = st.file_uploader("Upload Image", type=["jpg", "png"])
    
    if uploaded_file:
        file_bytes = np.asarray(bytearray(uploaded_file.read()), dtype=np.uint8)
        img = cv2.imdecode(file_bytes, 1)
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        
        st.image(img_rgb, width="stretch")
        
        # Average RGB channels
        r_avg = np.mean(img_rgb[:,:,0])
        g_avg = np.mean(img_rgb[:,:,1])
        b_avg = np.mean(img_rgb[:,:,2])

        rgb_total = r_avg + g_avg + b_avg

        # Brightness (0-255)
        brightness = np.mean(
        cv2.cvtColor(
        img_rgb,
        cv2.COLOR_RGB2GRAY
        )
    )

        if rgb_total > 0:

            red_percent = (
             r_avg/rgb_total
            )*100

            green_percent = (
                g_avg/rgb_total
            )*100

            blue_percent = (
                b_avg/rgb_total
            )*100

            st.write(
                f"Red: {red_percent:.2f}%"
            )

            st.write(
                f"Green: {green_percent:.2f}%"
            )

            st.write(
                f"Blue: {blue_percent:.2f}%"
            )

            st.write(
                f"Brightness: "
                f"{brightness:.2f}/255"
            )

            if brightness > 240:

                st.success(
                    "Image is mostly WHITE."
                )

            elif brightness < 15:

                st.warning(
                    "Image is mostly BLACK."
                )

        else:

            st.warning(
                "Pure black image."
            )
# --- PAGE 2: COLOUR PICKER ---
elif page == "Get Colour Code":

    st.title("🎯 Precision Colour Picker")
    st.info(
        "Click anywhere on the image to get RGB, HEX and Shade Gradient."
    )

    uploaded_file = st.file_uploader(
        "Upload Image",
        type=["jpg","png"],
        key="picker"
    )

    if uploaded_file:

        file_bytes = np.asarray(
            bytearray(uploaded_file.read()),
            dtype=np.uint8
        )

        img = cv2.imdecode(file_bytes, 1)
        img_rgb = cv2.cvtColor(
            img,
            cv2.COLOR_BGR2RGB
        )

        display_width = 700

        ratio = (
            display_width /
            img_rgb.shape[1]
        )

        display_height = int(
            img_rgb.shape[0] * ratio
        )

        resized_img = cv2.resize(
            img_rgb,
            (display_width, display_height)
        )

        # IMPORTANT: display image through component
        coords = streamlit_image_coordinates(
            resized_img,
            key="coords"
        )

        def rgb_to_hex(r,g,b):

            return (
                f'#{r:02x}'
                f'{g:02x}'
                f'{b:02x}'
            )

        def create_gradient(r,g,b):

            width = 500
            height = 80

            gradient = np.zeros(
                (height,width,3),
                dtype=np.uint8
            )

            picked = np.array([r,g,b])

            for x in range(width):

                pos = x/(width-1)

                if pos <= 0.5:

                    t = pos*2

                    colour = (
                        (1-t)
                        * np.array([255,255,255])
                        + t*picked
                    )

                else:

                    t = (pos-0.5)*2

                    colour = (
                        (1-t)
                        * picked
                        + t*np.array([0,0,0])
                    )

                gradient[:,x] = colour

            return gradient

        if coords:

            x = int(coords["x"])
            y = int(coords["y"])

            # Prevent out-of-bound click
            x = min(
                max(x,0),
                resized_img.shape[1]-1
            )

            y = min(
                max(y,0),
                resized_img.shape[0]-1
            )

            r,g,b = map(
                int,
                resized_img[y,x]
            )

            hex_val = rgb_to_hex(
                r,g,b
            )

            st.subheader(
                f"{hex_val}"
            )

            col1,col2 = st.columns(2)

            with col1:

                st.markdown(
                    f"""
                    <div style="
                    background:{hex_val};
                    width:120px;
                    height:120px;
                    border-radius:10px;
                    border:2px solid white;">
                    </div>
                    """,
                    unsafe_allow_html=True
                )

            with col2:

                st.write(
                    f"RGB: ({r}, {g}, {b})"
                )

                st.color_picker(
                    "Selected Shade",
                    value=hex_val,
                    disabled=True
                )

            gradient = create_gradient(
                r,g,b
            )

            center = (
                gradient.shape[1]//2,
                gradient.shape[0]//2
            )

            cv2.circle(
                gradient,
                center,
                8,
                (255,255,255),
                2
            )

            cv2.circle(
                gradient,
                center,
                10,
                (0,0,0),
                1
            )

            st.write(
                "White → Selected Colour → Black"
            )

            st.image(
                gradient,
                width="stretch"
            )