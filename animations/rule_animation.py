from manim import *


class RuleAnimation(Scene):
    def construct(self):
        # Title
        title = Text("5 + -8 = ?", font_size=44, color=YELLOW)
        title.to_edge(UP)
        self.play(Write(title))
        self.wait(0.5)

        # Show the two groups side by side
        hot_cup = self.create_cup(RED_B, "+5")
        hot_cup.move_to(LEFT * 4.5 + DOWN * 0.3)

        plus_sign = Text("+", font_size=40, color=WHITE)
        plus_sign.move_to(LEFT * 2.5 + DOWN * 0.3)

        cold_cup = self.create_cup(BLUE_B, "-8")
        cold_cup.move_to(LEFT * 0.5 + DOWN * 0.3)

        equals_sign = Text("=", font_size=40, color=WHITE)
        equals_sign.move_to(RIGHT * 1.5 + DOWN * 0.3)

        result_cup = self.create_cup(WHITE, "?")
        result_cup.move_to(RIGHT * 3.5 + DOWN * 0.3)

        self.play(
            FadeIn(hot_cup), FadeIn(cold_cup), FadeIn(result_cup),
            Write(plus_sign), Write(equals_sign)
        )

        # Place cubes
        hot_cubes = VGroup()
        for i in range(5):
            cube = Square(side_length=0.35, color=RED, fill_opacity=0.9)
            cube.move_to(LEFT * 4.5 + DOWN * 2.0 + UP * i * 0.4)
            hot_cubes.add(cube)

        cold_cubes = VGroup()
        for i in range(8):
            cube = Square(side_length=0.35, color=BLUE, fill_opacity=0.9)
            cube.move_to(LEFT * 0.5 + DOWN * 2.0 + UP * i * 0.4)
            cold_cubes.add(cube)

        self.play(FadeIn(hot_cubes), FadeIn(cold_cubes))
        self.wait(0.5)

        # Step 1: Identify which is smaller
        step1 = Text("Step 1: Which group is smaller?", font_size=22, color=WHITE)
        step1.next_to(title, DOWN, buff=0.2)
        self.play(Write(step1))
        self.wait(0.5)

        # Highlight hot cubes as smaller
        hot_box = SurroundingRectangle(hot_cubes, color=YELLOW, buff=0.15)
        smaller_label = Text("Smaller! (5)", font_size=18, color=YELLOW)
        smaller_label.next_to(hot_box, LEFT, buff=0.2)

        cold_box = SurroundingRectangle(cold_cubes, color=BLUE_B, buff=0.15)
        larger_label = Text("Larger (8)", font_size=18, color=BLUE_B)
        larger_label.next_to(cold_box, RIGHT, buff=0.2)

        self.play(Create(hot_box), FadeIn(smaller_label))
        self.play(Create(cold_box), FadeIn(larger_label))
        self.wait(1)

        # Step 2: Smaller one gets fully cancelled
        self.play(FadeOut(step1))
        step2 = Text("Step 2: The smaller group gets FULLY cancelled", font_size=22, color=WHITE)
        step2.next_to(title, DOWN, buff=0.2)
        self.play(Write(step2))
        self.wait(0.5)

        # Move all hot cubes into result
        result_stack_pos = RIGHT * 3.5 + DOWN * 2.0
        self.play(
            *[hot_cubes[i].animate.move_to(result_stack_pos + UP * i * 0.4) for i in range(5)],
            run_time=0.8, path_arc=-PI / 4
        )
        self.wait(0.3)

        # Move cold cubes one by one, cancel the 5 hot cubes
        self.play(FadeOut(hot_box), FadeOut(smaller_label), FadeOut(cold_box), FadeOut(larger_label))

        # Move 5 cold cubes to meet 5 hot cubes and cancel all at once
        cancel_animations = []
        cold_to_cancel = [cold_cubes[7 - i] for i in range(5)]
        hot_targets = [hot_cubes[4 - i] for i in range(5)]

        for cold_cube, hot_target in zip(cold_to_cancel, hot_targets):
            cancel_animations.append(cold_cube.animate.move_to(hot_target.get_center()))

        self.play(*cancel_animations, run_time=0.8, path_arc=-PI / 4)

        # Flash and remove all pairs at once
        flash_animations = []
        fade_animations = []
        for cold_cube, hot_target in zip(cold_to_cancel, hot_targets):
            flash_animations.append(Flash(hot_target.get_center(), color=YELLOW, flash_radius=0.3))
            fade_animations.append(FadeOut(hot_target))
            fade_animations.append(FadeOut(cold_cube))

        self.play(*flash_animations, *fade_animations, run_time=0.6)

        # Pause at zero
        self.play(FadeOut(step2))
        zero_msg = Text("All 5 hot cubes cancelled! Result so far: 0", font_size=22, color=YELLOW)
        zero_msg.next_to(title, DOWN, buff=0.2)
        self.play(FadeIn(zero_msg))
        self.wait(1.5)
        self.play(FadeOut(zero_msg))

        # Step 3: Sign comes from the larger group
        step3 = Text("Step 3: The sign comes from the LARGER group", font_size=22, color=WHITE)
        step3.next_to(title, DOWN, buff=0.2)
        self.play(Write(step3))
        self.wait(0.5)

        sign_explain = Text("Larger group was COLD (negative)", font_size=20, color=BLUE)
        sign_explain.move_to(ORIGIN + UP * 0.3)
        arrow = Text("So the answer will be NEGATIVE", font_size=20, color=BLUE_B)
        arrow.next_to(sign_explain, DOWN, buff=0.3)

        self.play(FadeIn(sign_explain))
        self.wait(0.5)
        self.play(FadeIn(arrow))
        self.wait(1)
        self.play(FadeOut(step3), FadeOut(sign_explain), FadeOut(arrow))

        # Step 4: Leftover = Larger - Smaller
        step4 = Text("Step 4: Subtract: Larger - Smaller = 8 - 5 = 3", font_size=22, color=WHITE)
        step4.next_to(title, DOWN, buff=0.2)
        self.play(Write(step4))
        self.wait(0.5)

        # Move remaining 3 cold cubes into result
        remaining_label = Text("3 cold cubes left over", font_size=18, color=BLUE)
        remaining_label.next_to(result_cup, UP, buff=1.5)
        self.play(FadeIn(remaining_label))

        for i in range(3):
            cold_cube = cold_cubes[2 - i]  # Remaining top cubes
            stay_pos = result_stack_pos + UP * i * 0.4
            self.play(
                cold_cube.animate.move_to(stay_pos),
                run_time=0.6,
                path_arc=-PI / 4
            )
            self.wait(0.2)

        self.wait(0.5)
        self.play(FadeOut(step4), FadeOut(remaining_label))

        # Zoom out (scale down) the cups to make room for the rule text
        all_cups = VGroup(hot_cup, cold_cup, result_cup, plus_sign, equals_sign)
        self.play(
            all_cups.animate.scale(0.6).shift(UP * 1.0),
            run_time=0.8
        )

        final_title = Text("5 + -8 = -(8 - 5) = -3", font_size=42, color=BLUE)
        final_title.to_edge(UP)

        # Rule summary at the bottom
        rule_box = VGroup()
        rule1 = Text("THE RULE:", font_size=24, color=YELLOW)
        rule2 = Text("1. Smaller group gets fully cancelled", font_size=20, color=WHITE)
        rule3 = Text("2. Sign = the larger group's sign", font_size=20, color=WHITE)
        rule4 = Text("3. Answer = Larger - Smaller", font_size=20, color=WHITE)
        rule_box.add(rule1, rule2, rule3, rule4)
        rule_box.arrange(DOWN, aligned_edge=LEFT, buff=0.2)
        rule_box.to_edge(DOWN, buff=0.5)

        self.play(Transform(title, final_title))
        self.wait(0.3)
        self.play(FadeIn(rule_box))
        self.wait(3)

    def create_cup(self, color, label_text):
        """Create a cup shape with label below."""
        cup = VGroup()
        cup_shape = Polygon(
            LEFT * 0.6 + DOWN * 2.5,
            RIGHT * 0.6 + DOWN * 2.5,
            RIGHT * 0.8 + UP * 1.8,
            LEFT * 0.8 + UP * 1.8,
            color=color,
            fill_opacity=0.1,
            stroke_width=2.5
        )
        label = Text(label_text, font_size=22, color=color)
        label.next_to(cup_shape, DOWN, buff=0.15)
        cup.add(cup_shape, label)
        return cup
