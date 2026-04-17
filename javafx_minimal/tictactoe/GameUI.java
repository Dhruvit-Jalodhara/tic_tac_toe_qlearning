package tictactoe;

import java.io.BufferedReader;
import java.io.File;
import java.io.InputStreamReader;

import javafx.animation.PauseTransition;
import javafx.geometry.Insets;
import javafx.geometry.Pos;
import javafx.scene.Scene;
import javafx.scene.control.Button;
import javafx.scene.control.Label;
import javafx.scene.layout.GridPane;
import javafx.scene.layout.HBox;
import javafx.scene.layout.VBox;
import javafx.stage.Stage;
import javafx.util.Duration;

public class GameUI {

    private int size = 3;
    private Button[][] buttons;
    private char[][] board;
    private char currentPlayer = 'X';

    private Label turnLabel;
    private GridPane boardPane;

    public void show(Stage stage) {
        Label titleLabel = new Label("Tic-Tac-Toe");
        titleLabel.setStyle("-fx-font-size: 22px;");

        Label levelLabel = new Label("Select Level");

        Button level1 = new Button("Level 1 - 3x3");
        Button level2 = new Button("Level 2 - 4x4");
        Button level3 = new Button("Level 3 - 5x5");
        Button level4 = new Button("Level 4 - 6x6");

        level1.setOnAction(e -> createGame(3));
        level2.setOnAction(e -> createGame(4));
        level3.setOnAction(e -> createGame(5));
        level4.setOnAction(e -> createGame(6));

        HBox levelBox = new HBox(10, level1, level2, level3, level4);
        levelBox.setAlignment(Pos.CENTER);

        turnLabel = new Label("Choose a level to start");

        Button restartButton = new Button("Restart");
        restartButton.setOnAction(e -> resetBoard());

        boardPane = new GridPane();
        boardPane.setHgap(6);
        boardPane.setVgap(6);
        boardPane.setAlignment(Pos.CENTER);

        VBox root = new VBox(15, titleLabel, levelLabel, levelBox, turnLabel, restartButton, boardPane);
        root.setAlignment(Pos.CENTER);
        root.setPadding(new Insets(20));

        Scene scene = new Scene(root, 700, 700);
        stage.setTitle("JavaFX Tic-Tac-Toe");
        stage.setScene(scene);
        stage.show();
    }

    private void createGame(int selectedSize) {
        size = selectedSize;
        currentPlayer = 'X';

        board = new char[size][size];
        buttons = new Button[size][size];
        boardPane.getChildren().clear();

        for (int row = 0; row < size; row++) {
            for (int col = 0; col < size; col++) {
                board[row][col] = ' ';

                Button button = new Button("");
                button.setMinSize(70, 70);
                button.setStyle("-fx-font-size: 22px;");

                final int currentRow = row;
                final int currentCol = col;
                button.setOnAction(e -> handleMove(currentRow, currentCol));

                buttons[row][col] = button;
                boardPane.add(button, col, row);
            }
        }

        turnLabel.setText("Your Turn: X");
    }

    private void handleMove(int row, int col) {
        if (buttons == null || board == null) {
            return;
        }

        if (currentPlayer != 'X') {
            return;
        }

        if (board[row][col] != ' ') {
            return;
        }

        placeMove(row, col, 'X');

        currentPlayer = 'O';
        turnLabel.setText("Computer Turn: O");
        computerMoveFromBackend();
    }

    private void computerMoveFromBackend() {
        try {
            String boardText = buildBoardText();
            File projectDir = new File("/Users/dhruvitjalodhara/programming/python/project/tic_tac_toe_qlearning");

            ProcessBuilder processBuilder = new ProcessBuilder("python3", "ai_move.py", String.valueOf(size), boardText);
            processBuilder.directory(projectDir);
            processBuilder.redirectErrorStream(true);

            Process process = processBuilder.start();
            BufferedReader reader = new BufferedReader(new InputStreamReader(process.getInputStream()));
            String output = reader.readLine();
            process.waitFor();

            if (output == null || output.startsWith("ERROR:")) {
                turnLabel.setText("Backend Error");
                currentPlayer = 'X';
                return;
            }

            if (output.equals("STATUS:DRAW")) {
                showResultAndReset("Draw");
                return;
            }

            if (output.equals("STATUS:HUMAN_WIN")) {
                showResultAndReset("You Win");
                return;
            }

            if (output.equals("STATUS:AI_WIN")) {
                showResultAndReset("Computer Wins");
                return;
            }

            if (output.startsWith("MOVE:")) {
                String movePart = output.substring(5);
                String[] mainParts = movePart.split(":");
                String[] positionParts = mainParts[0].split(",");
                int row = Integer.parseInt(positionParts[0]);
                int col = Integer.parseInt(positionParts[1]);
                String status = mainParts[1];

                if (board[row][col] == ' ') {
                    placeMove(row, col, 'O');
                }

                if (status.equals("AI_WIN")) {
                    showResultAndReset("Computer Wins");
                    return;
                }

                if (status.equals("DRAW")) {
                    showResultAndReset("Draw");
                    return;
                }
            }

            currentPlayer = 'X';
            turnLabel.setText("Your Turn: X");

        } catch (Exception e) {
            turnLabel.setText("Backend Error");
            currentPlayer = 'X';
        }
    }

    private String buildBoardText() {
        StringBuilder builder = new StringBuilder();

        for (int row = 0; row < size; row++) {
            for (int col = 0; col < size; col++) {
                builder.append(board[row][col]);
                if (!(row == size - 1 && col == size - 1)) {
                    builder.append(",");
                }
            }
        }

        return builder.toString();
    }

    private void placeMove(int row, int col, char player) {
        board[row][col] = player;
        buttons[row][col].setText(String.valueOf(player));
        buttons[row][col].setDisable(true);
    }

    private void showResultAndReset(String message) {
        turnLabel.setText(message);
        setBoardDisabled(true);

        PauseTransition pause = new PauseTransition(Duration.seconds(1.5));
        pause.setOnFinished(e -> resetBoard());
        pause.play();
    }

    private void setBoardDisabled(boolean disabled) {
        if (buttons == null) {
            return;
        }

        for (int row = 0; row < size; row++) {
            for (int col = 0; col < size; col++) {
                if (board[row][col] == ' ') {
                    buttons[row][col].setDisable(disabled);
                }
            }
        }
    }

    private void resetBoard() {
        if (buttons == null || board == null) {
            return;
        }

        currentPlayer = 'X';

        for (int row = 0; row < size; row++) {
            for (int col = 0; col < size; col++) {
                board[row][col] = ' ';
                buttons[row][col].setText("");
                buttons[row][col].setDisable(false);
            }
        }

        turnLabel.setText("Your Turn: X");
    }
}
