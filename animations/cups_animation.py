from manim import *


class CupsAnimation(Scene):
    def construct(self):
        # Title
        title = Text("5 + -8 = ?", font_size=48, color=YELLOW)
        title.to_edge(UP)
        self.play(Write(title))
        self.wait(0.5)

        # Draw two cups (trapezoid shapes)
        hot_cup = self.create_cup(RED_B, "Hot Cup")
        hot_cup.move_to(LEFT * 3 + DOWN * 0.5)

        cold_cup = self.create_cup(BLUE_B, "Cold Cup")
        cold_cup.move_to(RIGHT * 3 + DOWN * 0.5)

        self.play(FadeIn(hot_cup), FadeIn(cold_cup))
        self.wait(0.3)

        # Place 5 hot cubes stacked in the hot cup
        hot_cubes = VGroup()
        for i in range(5):
            cube = Square(side_length=0.4, color=RED, fill_opacity=0.9)
            cube.move_to(LEFT * 3 + DOWN * 2.0 + UP * i * 0.45)
            hot_cubes.add(cube)

        hot_count = Text("+5", font_size=28, color=RED)
        hot_count.next_to(hot_cup, DOWN, buff=0.3)

        self.play(FadeIn(hot_count))
        for cube in hot_cubes:
            self.play(FadeIn(cube, shift=UP * 0.3), run_time=0.2)
        self.wait(0.3)

        # Place 8 cold cubes stacked in the cold cup
        cold_cubes = VGroup()
        for i in range(8):
            cube = Square(side_length=0.4, color=BLUE, fill_opacity=0.9)
            cube.move_to(RIGHT * 3 + DOWN * 2.0 + UP * i * 0.45)
            cold_cubes.add(cube)

        cold_count = Text("-8", font_size=28, color=BLUE)
        cold_count.next_to(cold_cup, DOWN, buff=0.3)

        self.play(FadeIn(cold_count))
        for cube in cold_cubes:
            self.play(FadeIn(cube, shift=UP * 0.3), run_time=0.2)
        self.wait(0.5)

        # Instruction
        instruction = Text("Moving cold cubes into the hot cup, one by one...", font_size=22, color=WHITE)
        instruction.next_to(title, DOWN, buff=0.3)
        self.play(Write(instruction))
        self.wait(0.5)

        # Score tracker
        score = 5
        score_text = Text(f"Result: +{score}", font_size=30, color=RED)
        score_text.to_edge(DOWN, buff=0.4)
        self.play(Write(score_text))
        self.wait(0.3)

        # Move cold cubes one by one into hot cup
        for i in range(8):
            cold_cube = cold_cubes[7 - i]  # Take from top of cold cup

            if i < 5:
                # Move cold cube to hot cup, cancel with a hot cube
                hot_target = hot_cubes[4 - i]  # Top hot cube
                target_pos = hot_target.get_center()

                # Animate the arc movement
                self.play(
                    cold_cube.animate.move_to(target_pos),
                    run_time=0.6,
                    path_arc=-PI / 3
                )

                # Cancel flash
                self.play(
                    Flash(target_pos, color=YELLOW, flash_radius=0.3),
                    FadeOut(hot_target),
                    FadeOut(cold_cube),
                    run_time=0.4
                )

                score -= 1
                if score > 0:
                    new_text = f"Result: +{score}"
                    color = RED
                elif score == 0:
                    new_text = "Result: 0"
                    color = YELLOW
                else:
                    new_text = f"Result: {score}"
                    color = BLUE

                new_score = Text(new_text, font_size=30, color=color)
                new_score.to_edge(DOWN, buff=0.4)
                self.play(Transform(score_text, new_score), run_time=0.3)

                # Show what happened
                if score == 0:
                    zero_msg = Text("All hot cubes cancelled! Reached zero.", font_size=20, color=YELLOW)
                    zero_msg.move_to(ORIGIN)
                    self.play(FadeIn(zero_msg))
                    self.wait(0.8)
                    self.play(FadeOut(zero_msg))

            else:
                # No hot cubes left, cold cube stays in the hot cup
                stay_pos = LEFT * 3 + DOWN * 2.0 + UP * (i - 5) * 0.45

                self.play(
                    cold_cube.animate.move_to(stay_pos),
                    run_time=0.6,
                    path_arc=-PI / 3
                )

                score -= 1
                new_text = f"Result: {score}"
                new_score = Text(new_text, font_size=30, color=BLUE)
                new_score.to_edge(DOWN, buff=0.4)
                self.play(Transform(score_text, new_score), run_time=0.3)

        self.wait(0.5)

        # Final result
        self.play(FadeOut(instruction), FadeOut(hot_count), FadeOut(cold_count))

        result = Text("5 + -8 = -3", font_size=48, color=BLUE)
        result.move_to(ORIGIN + UP * 0.5)

        explanation = Text("3 cold cubes remain with nothing to cancel!", font_size=24, color=BLUE_B)
        explanation.next_to(result, DOWN, buff=0.4)

        self.play(Transform(title, result))
        self.play(FadeIn(explanation))
        self.wait(2)

    def create_cup(self, color, label_text):
        """Create a cup shape (trapezoid) with label."""
        cup = VGroup()
        # Cup body (taller trapezoid to fit 8 cubes)
        cup_shape = Polygon(
            LEFT * 0.8 + DOWN * 2.5,
            RIGHT * 0.8 + DOWN * 2.5,
            RIGHT * 1.0 + UP * 2.0,
            LEFT * 1.0 + UP * 2.0,
            color=color,
            fill_opacity=0.15,
            stroke_width=3
        )
        label = Text(label_text, font_size=20, color=color)
        label.next_to(cup_shape, UP, buff=0.2)
        cup.add(cup_shape, label)
        return cup
