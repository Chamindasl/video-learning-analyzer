from manim import *


class ColdOverwhelmHot(Scene):
    def construct(self):
        # Title
        title = Text("5 + -8 = ?", font_size=48, color=YELLOW)
        title.to_edge(UP)
        self.play(Write(title))
        self.wait(0.5)

        # Create 5 hot cubes (red)
        hot_cubes = VGroup()
        for i in range(5):
            cube = Square(side_length=0.6, color=RED, fill_opacity=0.8)
            cube.move_to(LEFT * 2.5 + RIGHT * i * 0.8)
            hot_cubes.add(cube)

        hot_label = Text("5 Hot Cubes", font_size=24, color=RED)
        hot_label.next_to(hot_cubes, UP, buff=0.3)

        self.play(FadeIn(hot_label))
        for cube in hot_cubes:
            self.play(FadeIn(cube, scale=0.5), run_time=0.3)
        self.wait(0.5)

        # Score tracker
        score = 5
        score_text = Text(f"Temperature: +{score}", font_size=28, color=WHITE)
        score_text.to_edge(DOWN, buff=0.5)
        self.play(Write(score_text))
        self.wait(0.5)

        # Now add cold cubes one by one
        adding_label = Text("Now adding 8 cold cubes...", font_size=24, color=BLUE)
        adding_label.next_to(title, DOWN, buff=0.3)
        self.play(Write(adding_label))
        self.wait(0.5)

        # Cold cubes will appear from the right and pair with hot cubes
        for i in range(8):
            # Create cold cube coming in
            cold_cube = Square(side_length=0.6, color=BLUE, fill_opacity=0.8)
            cold_cube.move_to(RIGHT * 5)

            self.play(FadeIn(cold_cube, shift=LEFT), run_time=0.3)

            if i < 5:
                # Pair with a hot cube and cancel
                hot_target = hot_cubes[4 - i]  # Cancel from right to left
                cold_cube.generate_target()
                cold_cube.target.move_to(hot_target.get_center())

                self.play(MoveToTarget(cold_cube), run_time=0.4)

                # Flash and fade both
                cancel_text = Text("Cancel!", font_size=20, color=YELLOW)
                cancel_text.move_to(hot_target.get_center() + UP * 0.5)

                self.play(
                    Flash(hot_target.get_center(), color=YELLOW, flash_radius=0.4),
                    FadeOut(hot_target),
                    FadeOut(cold_cube),
                    FadeIn(cancel_text),
                    run_time=0.5
                )
                self.play(FadeOut(cancel_text), run_time=0.2)

                score -= 1
                new_score_str = f"Temperature: {'+' if score > 0 else ''}{score}"
                new_score = Text(new_score_str, font_size=28, color=WHITE if score > 0 else YELLOW)
                new_score.to_edge(DOWN, buff=0.5)
                self.play(Transform(score_text, new_score), run_time=0.3)

            else:
                # No more hot cubes to cancel - cold cubes stay
                remaining_pos = LEFT * 1.5 + RIGHT * (i - 5) * 0.8 + DOWN * 1
                cold_cube.generate_target()
                cold_cube.target.move_to(remaining_pos)

                no_pair = Text("No hot cube to cancel!", font_size=18, color=BLUE_B)
                no_pair.move_to(remaining_pos + UP * 0.7)

                self.play(MoveToTarget(cold_cube), run_time=0.4)
                self.play(FadeIn(no_pair), run_time=0.3)
                self.play(FadeOut(no_pair), run_time=0.2)

                score -= 1
                new_score_str = f"Temperature: {score}"
                new_score = Text(new_score_str, font_size=28, color=BLUE)
                new_score.to_edge(DOWN, buff=0.5)
                self.play(Transform(score_text, new_score), run_time=0.3)

        self.wait(0.5)

        # Final result
        self.play(FadeOut(adding_label), FadeOut(hot_label))

        result = Text("5 + -8 = -3", font_size=48, color=BLUE)
        result.move_to(ORIGIN + UP * 0.5)

        explanation = Text("Cold overwhelmed the heat!\nWe crossed zero into negative.", font_size=24, color=BLUE_B)
        explanation.next_to(result, DOWN, buff=0.5)

        self.play(Transform(title, result))
        self.play(FadeIn(explanation))
        self.wait(2)
