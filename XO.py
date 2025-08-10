from kivymd.app import MDApp
from kivymd.uix.label import MDLabel
from kivymd.uix.button import MDRaisedButton, MDFlatButton
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.dialog import MDDialog
from kivymd.uix.toolbar import MDTopAppBar
from kivy.uix.gridlayout import GridLayout
from kivy.clock import Clock
from kivy.utils import get_color_from_hex
from kivymd.uix.textfield import MDTextField


class TicTacToeGame:
    def __init__(self):
        self.board = [""] * 9
        self.current_player = "X"
        self.scores = {"X": 0, "O": 0}

    def reset_board(self):
        self.board = [""] * 9
        self.current_player = "X"

    def reset_scores(self):
        self.scores = {"X": 0, "O": 0}

    def make_move(self, index):
        if self.board[index] == "":
            self.board[index] = self.current_player
            return True
        return False

    def switch_player(self):
        self.current_player = "O" if self.current_player == "X" else "X"

    def check_winner(self):
        wins = [
            [0, 1, 2], [3, 4, 5], [6, 7, 8],
            [0, 3, 6], [1, 4, 7], [2, 5, 8],
            [0, 4, 8], [2, 4, 6]
        ]
        for a, b, c in wins:
            if self.board[a] == self.board[b] == self.board[c] != "":
                return self.board[a]
        if "" not in self.board:
            return "Draw"
        return None


class TicTacToeMDApp(MDApp):
    def build(self):
        self.theme_cls.primary_palette = "Teal"
        self.theme_cls.theme_style = "Dark"
        
        self.user_name = None  # Variable to store the user's name

        self.game = TicTacToeGame()

        self.main_layout = MDBoxLayout(orientation="vertical", spacing=10, padding=10)

        top_bar = MDTopAppBar(
            title="Tic-Tac-Toe",
            elevation=4,
            right_action_items=[["theme-light-dark", lambda x: self.toggle_theme()]]
        )
        self.main_layout.add_widget(top_bar)

        self.score_label = MDLabel(
            text=self.get_score_text(),
            halign="center",
            font_style="H6",
            theme_text_color="Custom",
            text_color=self.get_color("primary")
        )

        # Initial status label text with generic "Player X's turn" since username is not known yet
        self.status_label = MDLabel(
            text="Waiting for Player's name...",
            halign="center",
            font_style="H6",
            theme_text_color="Custom",
            text_color=self.get_color("status_x")
        )

        self.grid = GridLayout(cols=3, rows=3, spacing=5, size_hint=(1, 0.7))
        self.buttons = []
        for _ in range(9):
            btn = MDRaisedButton(
                text="",
                font_size=32,
                md_bg_color=self.get_color("tile_bg"),
                size_hint=(1, 1),
                text_color=self.get_color("tile_text")
            )
            btn.bind(on_release=self.make_move)
            self.buttons.append(btn)
            self.grid.add_widget(btn)

        self.main_layout.add_widget(self.score_label)
        self.main_layout.add_widget(self.status_label)
        self.main_layout.add_widget(self.grid)

        Clock.schedule_once(lambda dt: self.show_name_prompt(), 0.5)  # Show name prompt at the start
        return self.main_layout

    def show_name_prompt(self):
        """Show a dialog to ask for the player's name before starting the game."""
        self.dialog = MDDialog(
            title="Enter Your Name",
            type="custom",
            content_cls=MDTextField(
                hint_text="Enter your name",
                max_text_length=20,
                size_hint=(None, None),
                width=300
            ),
            buttons=[
                MDFlatButton(
                    text="Start", 
                    on_release=self.start_game
                ),
            ],
            auto_dismiss=False
        )
        self.dialog.open()

    def start_game(self, instance):
        """Start the game after receiving the user's name."""
        self.user_name = self.dialog.content_cls.text
        if not self.user_name.strip():
            self.user_name = "Player"  # Default name if no input is provided
        self.dialog.dismiss()
        # Update score label and status label with user's name right after getting
        self.score_label.text = self.get_score_text()
        self.update_status_color()

    def handle_result(self, result):
        """Handle the result when the game ends."""
        if result == "X":
            # Update score for player X
            self.game.scores["X"] += 1
            winner_name = self.user_name if self.user_name else "Player X"
            message = f"{winner_name} wins this round!"
        elif result == "O":
            # Update score for player O (computer)
            self.game.scores["O"] += 1
            message = "Balaji wins this round!"
        else:
            message = "It's a draw!"

        self.status_label.text = message
        self.status_label.text_color = self.get_color("draw")
        self.score_label.text = self.get_score_text()

        if self.game.scores["X"] >= 3 or self.game.scores["O"] >= 3:
            winner = "X" if self.game.scores["X"] >= 3 else "O"
            Clock.schedule_once(lambda dt: self.show_final_winner(winner), 1)
        else:
            Clock.schedule_once(lambda dt: self.reset_board(), 1.5)

    def show_final_winner(self, winner):
        """Show the final winner after one player wins 3 rounds."""
        winner_name = self.user_name if winner == "X" else "Player O"
        self.dialog = MDDialog(
            title="🏆 Game Over",
            text=f"{winner_name} wins the game!",
            buttons=[MDFlatButton(text="Play Again", on_release=self.reset_game)],
            auto_dismiss=False
        )
        self.dialog.open()

    def toggle_theme(self):
        self.theme_cls.theme_style = "Light" if self.theme_cls.theme_style == "Dark" else "Dark"
        self.refresh_colors()

    def refresh_colors(self):
        self.score_label.text_color = self.get_color("primary")
        self.update_status_color()
        for btn in self.buttons:
            if btn.text == "":
                btn.md_bg_color = self.get_color("tile_bg")
                btn.text_color = self.get_color("tile_text")

    def get_color(self, role):
        if self.theme_cls.theme_style == "Dark":
            return {
                "primary": get_color_from_hex("#80DEEA"),
                "status_x": get_color_from_hex("#81C784"),
                "status_o": get_color_from_hex("#EF9A9A"),
                "draw": get_color_from_hex("#FFD54F"),
                "tile_bg": get_color_from_hex("#424242"),
                "tile_text": get_color_from_hex("#E0E0E0"),
            }[role]
        else:
            return {
                "primary": get_color_from_hex("#00796B"),
                "status_x": get_color_from_hex("#2E7D32"),
                "status_o": get_color_from_hex("#C62828"),
                "draw": get_color_from_hex("#FBC02D"),
                "tile_bg": get_color_from_hex("#EEEEEE"),
                "tile_text": get_color_from_hex("#000000"),
            }[role]

    def get_score_text(self):
        player_name = self.user_name if self.user_name else "X"
        return f"Scores - {player_name}: {self.game.scores['X']}  |  Balaji: {self.game.scores['O']}"

    def make_move(self, instance):
        index = self.buttons.index(instance)
        if self.game.current_player != "X":
            return  # Only human plays

        if self.game.make_move(index):
            self.update_button(instance)
            winner = self.game.check_winner()
            if winner:
                self.handle_result(winner)
            else:
                self.game.switch_player()
                self.update_status_color()
                Clock.schedule_once(lambda dt: self.computer_move(), 0.5)

    def computer_move(self):
        for i, val in enumerate(self.game.board):
            if val == "":
                self.game.make_move(i)
                self.update_button(self.buttons[i])
                break

        winner = self.game.check_winner()
        if winner:
            self.handle_result(winner)
        else:
            self.game.switch_player()
            self.update_status_color()

    def update_button(self, button):
        player = self.game.current_player
        button.text = player
        button.md_bg_color = get_color_from_hex("#29B6F6") if player == "X" else get_color_from_hex("#66BB6A")
        button.text_color = get_color_from_hex("#FFFFFF")

    def update_status_color(self):
        if self.game.current_player == "X":
            player_display_name = self.user_name if self.user_name else "Player"
        else:
            player_display_name = "Balaji"
        self.status_label.text = f"{player_display_name}'s turn"
        self.status_label.text_color = (
            self.get_color("status_x") if self.game.current_player == "X" else self.get_color("status_o")
        )

    def reset_board(self, *args):
        self.game.reset_board()
        for btn in self.buttons:
            btn.text = ""
            btn.md_bg_color = self.get_color("tile_bg")
            btn.text_color = self.get_color("tile_text")
        self.update_status_color()

    def reset_game(self, *args):
        self.game.reset_board()
        self.game.reset_scores()
        for btn in self.buttons:
            btn.text = ""
            btn.md_bg_color = self.get_color("tile_bg")
            btn.text_color = self.get_color("tile_text")
        self.score_label.text = self.get_score_text()
        self.status_label.text = "Waiting for Player's name..."
        self.update_status_color()
        if hasattr(self, 'dialog') and self.dialog:
            self.dialog.dismiss()

    def show_instructions(self):
        self.dialog = MDDialog(
            title="📋 Game Instructions",
            text=(
                "Welcome to Tic-Tac-Toe!\n\n"
                "➤ You play as X.\n"
                "➤ O plays automatically.\n"
                "➤ First to reach 3 points wins.\n"
                "➤ Use the top-right icon to switch Dark/Light mode.\n\n"
                "Tap Start to begin!"
            ),
            buttons=[MDFlatButton(text="Start", on_release=lambda x: self.dialog.dismiss())],
            auto_dismiss=False
        )
        self.dialog.open()


if __name__ == "__main__":
    TicTacToeMDApp().run()

