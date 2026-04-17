package tictactoe;

import javafx.application.Application;
import javafx.stage.Stage;

public class Main extends Application {

    @Override
    public void start(Stage stage) {
        GameUI gameUI = new GameUI();
        gameUI.show(stage);
    }

    public static void main(String[] args) {
        launch(args);
    }
}
