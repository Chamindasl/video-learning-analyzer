from manim import *


class ThreeCupsAnimation(Scene):
    def construct(self):
        # Title
        title = Text("5 + -8 = ?", font_size=44, color=YELLOW)
        title.to_edge(UP)
        self.play(Write(title))
        self.wait(0.5)

        # Layout: Hot Cup (left) + Cold Cup (center-left) = Result Cup (right)
        # With + and = signs between them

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
        self.wait(0.3)

        # Place 5 hot cubes in the hot cup
        hot_cubes = VGroup()
        for i in range(5):
            cube = Square(side_length=0.35, color=RED, fill_opacity=0.9)
            cube.move_to(LEFT * 4.5 + DOWN * 2.0 + UP * i * 0.4)
            hot_cubes.add(cube)

        for cube in hot_cubes:
            self.play(FadeIn(cube, shift=UP * 0.2), run_time=0.15)
        self.wait(0.2)

        # Place 8 cold cubes in the cold cup
        cold_cubes = VGroup()
        for i in range(8):
            cube = Square(side_length=0.35, color=BLUE, fill_opacity=0.9)
            cube.move_to(LEFT * 0.5 + DOWN * 2.0 + UP * i * 0.4)
            cold_cubes.add(cube)

        for cube in cold_cubes:
            self.play(FadeIn(cube, shift=UP * 0.2), run_time=0.15)
        self.wait(0.5)

        # Instruction
        instruction = Text("Pour both into the result cup...", font_size=20, color=WHITE)
        instruction.next_to(title, DOWN, buff=0.2)
        self.play(Write(instruction))
        self.wait(0.5)

        # Move hot cubes into result cup one by one
        result_stack_pos = RIGHT * 3.5 + DOWN * 2.0
        result_items = []

        # Move ALL hot cubes into result cup at once
        move_label = Text("Adding 5 hot cubes", font_size=18, color=RED)
        move_label.next_to(result_cup, UP, buff=1.5)
        self.play(FadeIn(move_label), run_time=0.3)

        animations = []
        for i in range(5):
            cube = hot_cubes[i]
            target_pos = result_stack_pos + UP * i * 0.4
            animations.append(cube.animate.move_to(target_pos))
            result_items.append(("hot", cube))

        self.play(*animations, run_time=0.8, path_arc=-PI / 4)

        self.play(FadeOut(move_label), run_time=0.2)
        self.wait(0.3)

        # Now move cold cubes into result cup one by one (slowly)
        move_label2 = Text("Now adding cold cubes, one by one...", font_size=18, color=BLUE)
        move_label2.next_to(result_cup, UP, buff=1.5)
        self.play(FadeIn(move_label2), run_time=0.3)

        score = 5
        hot_index = 4  # Top hot cube in result

        for i in range(8):
            cold_cube = cold_cubes[7 - i]  # Take from top

            if hot_index >= 0:
                # There's a hot cube to cancel with
                hot_target = result_items[hot_index][1]
                target_pos = hot_target.get_center()

                self.play(
                    cold_cube.animate.move_to(target_pos),
                    run_time=0.6,
                    path_arc=-PI / 4
                )

                # Cancel
                self.play(
                    Flash(target_pos, color=YELLOW, flash_radius=0.3),
                    FadeOut(hot_target),
                    FadeOut(cold_cube),
                    run_time=0.5
                )
                hot_index -= 1
                score -= 1

                # Pause at zero with a message
                if score == 0:
                    self.play(FadeOut(move_label2), run_time=0.2)
                    zero_msg = Text("All hot cubes cancelled!\nWe've reached ZERO.", font_size=22, color=YELLOW)
                    zero_msg.move_to(ORIGIN + UP * 0.5)
                    self.play(FadeIn(zero_msg))
                    self.wait(1.5)
                    self.play(FadeOut(zero_msg))

                    # New label for remaining cold cubes
                    move_label2 = Text("Still more cold cubes to add...", font_size=18, color=BLUE)
                    move_label2.next_to(result_cup, UP, buff=1.5)
                    self.play(FadeIn(move_label2), run_time=0.3)
                    self.wait(0.5)

            else:
                # No hot cubes left, cold cube stays in result
                cold_remaining = i - 5
                stay_pos = result_stack_pos + UP * cold_remaining * 0.4

                self.play(
                    cold_cube.animate.move_to(stay_pos),
                    run_time=0.6,
                    path_arc=-PI / 4
                )
                score -= 1
                self.wait(0.3)

        self.play(FadeOut(move_label2), run_time=0.2)
        self.wait(0.5)

        # Update result cup label
        self.play(FadeOut(instruction))

        # Final answer
        final_title = Text("5 + -8 = -3", font_size=44, color=BLUE)
        final_title.to_edge(UP)

        answer_label = Text("-3", font_size=28, color=BLUE)
        answer_label.next_to(result_cup, DOWN, buff=0.3)

        explanation = Text("3 cold cubes remain — answer is negative!", font_size=22, color=BLUE_B)
        explanation.to_edge(DOWN, buff=0.5)

        self.play(
            Transform(title, final_title),
            FadeIn(answer_label),
            FadeIn(explanation)
        )
        self.wait(2)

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
