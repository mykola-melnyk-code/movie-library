//
//  MovieLibraryApp.swift
//  MovieLibrary
//
//  Created by Mykola Melnyk on 15.12.2026.
//

import SwiftUI

@main
struct MovieLibraryApp: App {
    init() {
        #if DEBUG
            if LaunchOptions.isAutomated {
                UIView.setAnimationsEnabled(false)
            }
        #endif
    }

    var body: some Scene {
        WindowGroup {
            #if DEBUG
                if let screen = LaunchOptions.screen {
                    DebugScreen(screen: screen, scenario: LaunchOptions.scenario)
                } else {
                    ContentView()
                }
            #else
                ContentView()
            #endif
        }
    }
}
